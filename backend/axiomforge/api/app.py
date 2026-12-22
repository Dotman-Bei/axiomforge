# backend/axiomforge/api/app.py
from __future__ import annotations

import asyncio
import json
import time
from typing import Any, AsyncIterator, Literal

import z3
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse

from axiomforge.api.agents import ClauseRedlineDiff, FormalProofCertificate, run_raw_llm_decision
from axiomforge.api.config import Settings, load_settings
from axiomforge.api.dag_runner import DagRunner, EventBroker, FaultConfig
from axiomforge.api.db import AxiomDatabase
from axiomforge.api.llm_router import ByokConfig, LLMRouter, sanitize_error_message
from axiomforge.api.rate_limit import DualBucketRateLimiter, resolve_client_ip
from axiomforge.api.static_spa import mount_spa
from axiomforge.api.schemas import (
    AblationCaseInput,
    AblationCaseResultDTO,
    AblationRequest,
    AblationResponse,
    AblationSummaryDTO,
    AuditRunRequest,
    DecisionRequest,
    HealthResponse,
    PolicyVersionDetailDTO,
    PresetsResponse,
    ProvidersStatusDTO,
    RawLlmOutcomeDTO,
    RepairRunRequest,
    RunCheckpointDTO,
    RunDetailDTO,
    RunStartResponse,
)
from axiomforge.engine.evaluator import (
    DecisionResult,
    PayloadValidationError,
    evaluate_decision,
    synthesize_fallback_cases,
)
from axiomforge.engine.ir import AtomicClause, PolicyIR
from axiomforge.engine.presets import get_preset, list_presets, normalize_policy_text
from axiomforge.engine.verifier import VerificationReport


def _extract_byok(request: Request) -> ByokConfig | None:
    api_key = request.headers.get("x-llm-api-key", "").strip()
    if not api_key:
        return None
    raw_provider = request.headers.get("x-llm-provider", "gemini").strip().lower() or "gemini"
    provider: Literal["gemini", "groq"]
    if raw_provider == "gemini":
        provider = "gemini"
    elif raw_provider == "groq":
        provider = "groq"
    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid X-LLM-Provider header. Allowed values: 'gemini' or 'groq'.",
        )
    return ByokConfig(api_key=api_key, provider=provider)


def _enforce_rate_limit(
    request: Request,
    limiter: DualBucketRateLimiter,
    trust_proxy: bool,
    bucket: Literal["llm", "decide"],
) -> None:
    ip = resolve_client_ip(request, trust_proxy=trust_proxy)
    allowed, retry_after = limiter.check(ip, bucket)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=(
                f"Rate limit exceeded for {bucket} endpoint. "
                f"Retry in {retry_after}s or supply X-LLM-API-Key."
            ),
            headers={"Retry-After": str(retry_after)},
        )


def _hydrate_version(db: AxiomDatabase, version_row: dict[str, Any]) -> PolicyVersionDetailDTO:
    policy = db.get_policy(version_row["policy_id"])
    raw_text = policy["raw_text"] if policy else ""
    clauses = [AtomicClause.model_validate(c) for c in json.loads(version_row["clauses_json"])]
    ir = PolicyIR.model_validate_json(version_row["ir_json"])
    verification = VerificationReport.model_validate_json(version_row["verification_json"])
    redlines = (
        [ClauseRedlineDiff.model_validate(d) for d in json.loads(version_row["redline_diff_json"])]
        if version_row.get("redline_diff_json")
        else []
    )
    certificate = (
        FormalProofCertificate.model_validate_json(version_row["certificate_json"])
        if version_row.get("certificate_json")
        else None
    )
    return PolicyVersionDetailDTO(
        id=version_row["id"],
        policy_id=version_row["policy_id"],
        version_num=int(version_row["version_num"]),
        status=version_row["status"],
        raw_text=raw_text,
        clauses=clauses,
        ir=ir,
        verification=verification,
        redline_diffs=redlines,
        certificate=certificate,
        created_at=version_row["created_at"],
    )


def _resolve_target_version(
    db: AxiomDatabase,
    policy_id: str,
    version_id: str | None,
) -> dict[str, Any]:
    if version_id:
        row = db.get_policy_version(version_id)
        if row is None or row["policy_id"] != policy_id:
            raise HTTPException(status_code=404, detail="Policy version not found")
        return row
    row = db.get_latest_policy_version(policy_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Policy has no compiled versions")
    return row


def create_app(
    settings: Settings | None = None,
    router: LLMRouter | None = None,
) -> FastAPI:
    cfg = settings or load_settings()
    db = AxiomDatabase(cfg.db_path)
    llm_router = router or LLMRouter(cfg)
    broker = EventBroker()
    runner = DagRunner(db=db, router=llm_router, broker=broker)
    limiter = DualBucketRateLimiter(
        llm_rpm=cfg.llm_rate_limit_rpm,
        decide_rpm=cfg.decide_rate_limit_rpm,
    )

    app = FastAPI(title="AxiomForge API", version="0.1.0")
    app.state.settings = cfg
    app.state.db = db
    app.state.router = llm_router
    app.state.runner = runner

    @app.get("/health", response_model=HealthResponse)
    async def health() -> HealthResponse:
        return HealthResponse(
            status="ok",
            z3_version=z3.get_version_string(),
            db_ready=db.health_check(),
            providers=ProvidersStatusDTO(
                gemini_configured=llm_router.gemini_configured,
                groq_configured=llm_router.groq_configured,
            ),
            cache_entries=db.count_audit_cache(),
        )

    @app.get("/api/v1/presets", response_model=PresetsResponse)
    async def presets() -> PresetsResponse:
        return PresetsResponse(presets=list_presets())

    @app.post("/api/v1/runs/audit", response_model=RunStartResponse)
    async def start_audit(req: AuditRunRequest, request: Request) -> RunStartResponse:
        byok = _extract_byok(request)
        bucket: Literal["llm", "decide"] = "decide" if byok is not None else "llm"
        _enforce_rate_limit(request, limiter, cfg.trust_proxy, bucket)

        preset = get_preset(req.preset_key) if req.preset_key else None
        if req.preset_key and preset is None and not (req.policy_text and req.policy_text.strip()):
            raise HTTPException(status_code=404, detail=f"Unknown preset_key: {req.preset_key}")

        if req.policy_text and req.policy_text.strip():
            raw_text = normalize_policy_text(req.policy_text)
        elif preset is not None:
            raw_text = preset.policy_text
        else:
            raise HTTPException(status_code=422, detail="Provide either preset_key or non-empty policy_text")

        title = (
            req.title.strip()
            if req.title and req.title.strip()
            else (preset.title if preset else "Custom Enterprise Policy")
        )
        fc = FaultConfig(
            inject_formalizer_fault=req.inject_formalizer_fault,
            inject_primary_timeout=req.inject_primary_timeout,
        )
        started = await runner.start_audit_run(
            title=title,
            raw_text=raw_text,
            preset_key=req.preset_key,
            force_fresh=req.force_fresh,
            fault_config=fc,
            byok=byok,
        )
        return RunStartResponse(**started)

    @app.post("/api/v1/runs/repair", response_model=RunStartResponse)
    async def start_repair(req: RepairRunRequest, request: Request) -> RunStartResponse:
        byok = _extract_byok(request)
        bucket: Literal["llm", "decide"] = "decide" if byok is not None else "llm"
        _enforce_rate_limit(request, limiter, cfg.trust_proxy, bucket)
        try:
            started = await runner.start_repair_run(
                policy_version_id=req.policy_version_id,
                inject_primary_timeout=req.inject_primary_timeout,
                byok=byok,
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return RunStartResponse(**started)

    @app.get("/api/v1/runs/{run_id}", response_model=RunDetailDTO)
    async def get_run(run_id: str) -> RunDetailDTO:
        run = db.get_run(run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="Run not found")
        checkpoints = [
            RunCheckpointDTO(
                id=c["id"],
                node_name=c["node_name"],
                attempt=int(c["attempt"]),
                status=c["status"],
                input_data=json.loads(c["input_json"]),
                output_data=json.loads(c["output_json"]),
                provider=c["provider"],
                model=c["model"],
                latency_ms=float(c["latency_ms"]),
                prompt_tokens=int(c["prompt_tokens"]),
                completion_tokens=int(c["completion_tokens"]),
                error_detail=c["error_detail"],
                created_at=c["created_at"],
            )
            for c in db.list_checkpoints(run_id)
        ]
        version_dto = None
        if run.get("policy_version_id"):
            v_row = db.get_policy_version(run["policy_version_id"])
            if v_row is not None:
                version_dto = _hydrate_version(db, v_row)
        return RunDetailDTO(
            id=run["id"],
            policy_id=run["policy_id"],
            policy_version_id=run["policy_version_id"],
            mode=run["mode"],
            status=run["status"],
            cache_hit=bool(run["cache_hit"]),
            original_run_id=run["original_run_id"],
            original_created_at=run["original_created_at"],
            total_latency_ms=float(run["total_latency_ms"]),
            total_tokens=int(run["total_tokens"]),
            error_detail=run["error_detail"],
            started_at=run["started_at"],
            finished_at=run["finished_at"],
            checkpoints=checkpoints,
            policy_version=version_dto,
        )

    @app.get("/api/v1/runs/{run_id}/stream")
    async def stream_run(run_id: str, request: Request) -> StreamingResponse:
        run = db.get_run(run_id)
        if run is None:
            raise HTTPException(status_code=404, detail="Run not found")
        raw_last_id = request.headers.get("last-event-id", "0").strip()
        try:
            last_seq = max(0, int(raw_last_id))
        except ValueError:
            last_seq = 0

        async def event_gen() -> AsyncIterator[str]:
            q = broker.subscribe(run_id)
            seen_seq = last_seq
            terminal = {"run_completed", "run_failed"}
            try:
                for ev in db.list_events(run_id, after_seq=seen_seq):
                    seen_seq = int(ev["seq"])
                    yield f"id: {seen_seq}\nevent: {ev['event_type']}\ndata: {ev['payload_json']}\n\n"
                    if ev["event_type"] in terminal:
                        return
                while True:
                    if await request.is_disconnected():
                        return
                    try:
                        ev = await asyncio.wait_for(q.get(), timeout=15.0)
                    except asyncio.TimeoutError:
                        yield ": keepalive\n\n"
                        cur = db.get_run(run_id)
                        if cur and cur["status"] in ("completed", "failed"):
                            for missed in db.list_events(run_id, after_seq=seen_seq):
                                seen_seq = int(missed["seq"])
                                yield (
                                    f"id: {seen_seq}\nevent: {missed['event_type']}\n"
                                    f"data: {missed['payload_json']}\n\n"
                                )
                            return
                        continue
                    seq = int(ev["seq"])
                    if seq <= seen_seq:
                        continue
                    seen_seq = seq
                    data_str = json.dumps(ev["payload"], sort_keys=True)
                    yield f"id: {seq}\nevent: {ev['event_type']}\ndata: {data_str}\n\n"
                    if ev["event_type"] in terminal:
                        return
            finally:
                broker.unsubscribe(run_id, q)

        return StreamingResponse(
            event_gen(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    @app.get(
        "/api/v1/policies/{policy_id}/versions/{version_id}",
        response_model=PolicyVersionDetailDTO,
    )
    async def get_policy_version(policy_id: str, version_id: str) -> PolicyVersionDetailDTO:
        row = _resolve_target_version(db, policy_id, version_id)
        return _hydrate_version(db, row)

    @app.get("/api/v1/policies/{policy_id}/versions/{version_id}/certificate")
    async def download_certificate(policy_id: str, version_id: str) -> Response:
        row = _resolve_target_version(db, policy_id, version_id)
        if row["status"] != "CERTIFIED_SAFE" or not row.get("certificate_json"):
            raise HTTPException(
                status_code=409,
                detail="Policy version is not CERTIFIED_SAFE; run autonomous repair first.",
            )
        return JSONResponse(
            content=json.loads(row["certificate_json"]),
            headers={
                "Content-Disposition": f'attachment; filename="axiomforge-certificate-{version_id}.json"'
            },
        )

    @app.post("/api/v1/policies/{policy_id}/decide", response_model=DecisionResult)
    async def decide(policy_id: str, req: DecisionRequest, request: Request) -> DecisionResult:
        _enforce_rate_limit(request, limiter, cfg.trust_proxy, "decide")
        row = _resolve_target_version(db, policy_id, req.version_id)
        ir = PolicyIR.model_validate_json(row["ir_json"])
        try:
            result = evaluate_decision(ir, req.payload)
        except PayloadValidationError as exc:
            raise HTTPException(status_code=422, detail=exc.errors) from exc
        db.log_decision(
            policy_version_id=row["id"],
            input_json=json.dumps(req.payload, sort_keys=True),
            decision=result.decision,
            proof_hash=result.proof_hash,
            z3_verified=result.z3_verified,
            latency_ms=result.latency_ms,
        )
        return result

    @app.post("/api/v1/policies/{policy_id}/ablate", response_model=AblationResponse)
    async def ablate(policy_id: str, req: AblationRequest, request: Request) -> AblationResponse:
        byok = _extract_byok(request)
        bucket: Literal["llm", "decide"] = "decide" if byok is not None else "llm"
        _enforce_rate_limit(request, limiter, cfg.trust_proxy, bucket)

        policy = db.get_policy(policy_id)
        if policy is None:
            raise HTTPException(status_code=404, detail="Policy not found")
        row = _resolve_target_version(db, policy_id, req.version_id)
        ir = PolicyIR.model_validate_json(row["ir_json"])
        verification = VerificationReport.model_validate_json(row["verification_json"])

        cases: list[AblationCaseInput] = []
        if req.cases:
            cases = req.cases[:3]
        else:
            preset = get_preset(policy["preset_key"]) if policy.get("preset_key") else None
            if preset is not None:
                valid_preset_cases: list[AblationCaseInput] = []
                for c in preset.adversarial_cases[:3]:
                    try:
                        evaluate_decision(ir, c.payload)
                        valid_preset_cases.append(AblationCaseInput(label=c.label, payload=c.payload))
                    except PayloadValidationError:
                        continue
                cases = valid_preset_cases
            if not cases:
                extracted: list[AblationCaseInput] = []
                for idx, d in enumerate(verification.contradictions[:2], start=1):
                    extracted.append(AblationCaseInput(label=f"Contradiction Witness #{idx}", payload=d.counterexample))
                for idx, d in enumerate(verification.invariant_breaches[:2], start=1):
                    if len(extracted) < 3:
                        extracted.append(AblationCaseInput(label=f"Invariant Breach #{idx}", payload=d.counterexample))
                for idx, d in enumerate(verification.coverage_gaps[:2], start=1):
                    if len(extracted) < 3:
                        extracted.append(AblationCaseInput(label=f"Coverage Gap #{idx}", payload=d.counterexample))
                cases = extracted
            if not cases:
                cases = [
                    AblationCaseInput(label=f"Domain Boundary Case #{idx}", payload=p)
                    for idx, p in enumerate(synthesize_fallback_cases(ir), start=1)
                ]

        z3_results: list[DecisionResult] = []
        for c in cases:
            try:
                z3_results.append(evaluate_decision(ir, c.payload))
            except PayloadValidationError as exc:
                raise HTTPException(status_code=422, detail=exc.errors) from exc

        secrets = [s for s in (cfg.gemini_api_key, cfg.groq_api_key, byok.api_key if byok else "") if s]

        async def _eval_raw(case: AblationCaseInput) -> RawLlmOutcomeDTO:
            t0 = time.perf_counter_ns()
            try:
                dec, reason, resp = await run_raw_llm_decision(
                    llm_router,
                    raw_text=policy["raw_text"],
                    outcomes=ir.outcomes,
                    payload=case.payload,
                    byok=byok,
                )
                return RawLlmOutcomeDTO(
                    decision=dec,
                    reasoning=reason,
                    latency_ms=resp.latency_ms,
                    provider=resp.provider,
                    model=resp.model,
                    error=None,
                )
            except Exception as exc:
                elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
                return RawLlmOutcomeDTO(
                    decision=None,
                    reasoning="",
                    latency_ms=elapsed_ms,
                    provider=None,
                    model=None,
                    error=sanitize_error_message(str(exc), secrets),
                )

        raw_gathered = await asyncio.gather(*[_eval_raw(c) for c in cases], return_exceptions=True)
        raw_outcomes: list[RawLlmOutcomeDTO] = []
        for item in raw_gathered:
            if isinstance(item, BaseException):
                raw_outcomes.append(
                    RawLlmOutcomeDTO(
                        decision=None,
                        reasoning="",
                        latency_ms=0.0,
                        provider=None,
                        model=None,
                        error=sanitize_error_message(str(item), secrets),
                    )
                )
            else:
                raw_outcomes.append(item)

        results: list[AblationCaseResultDTO] = []
        speedups: list[float] = []
        agrees_count = 0
        raw_err_count = 0

        for case, raw_res, z3_res in zip(cases, raw_outcomes, z3_results, strict=True):
            if raw_res.error is not None or raw_res.decision is None:
                raw_err_count += 1
                agrees = False
                speedup = None
            else:
                agrees = raw_res.decision == z3_res.decision
                if agrees:
                    agrees_count += 1
                speedup = round(raw_res.latency_ms / max(z3_res.latency_ms, 0.01), 2)
                speedups.append(speedup)
            results.append(
                AblationCaseResultDTO(
                    label=case.label,
                    payload=case.payload,
                    raw_llm=raw_res,
                    z3_engine=z3_res,
                    agrees=agrees,
                    speedup_ratio=speedup,
                )
            )

        avg_raw = round(sum(r.raw_llm.latency_ms for r in results) / max(len(results), 1), 2)
        avg_z3 = round(sum(r.z3_engine.latency_ms for r in results) / max(len(results), 1), 3)
        avg_speedup = round(sum(speedups) / len(speedups), 2) if speedups else None

        return AblationResponse(
            policy_id=policy_id,
            policy_version_id=row["id"],
            results=results,
            summary=AblationSummaryDTO(
                total_cases=len(results),
                agreement_count=agrees_count,
                raw_llm_errors=raw_err_count,
                avg_raw_latency_ms=avg_raw,
                avg_z3_latency_ms=avg_z3,
                avg_speedup_ratio=avg_speedup,
            ),
        )

    mount_spa(app, cfg.frontend_dist)
    return app
