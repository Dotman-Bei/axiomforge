# backend/axiomforge/api/dag_runner.py
from __future__ import annotations

import asyncio
import hashlib
import json
import time
from collections import defaultdict
from dataclasses import dataclass
from typing import Any

from axiomforge.api.agents import (
    ClauseRedlineDiff,
    mint_formal_certificate,
    run_clause_extractor,
    run_formalizer_attempt,
    run_policy_mediator_attempt,
)
from axiomforge.api.db import AxiomDatabase
from axiomforge.api.llm_router import ByokConfig, LLMRouter, sanitize_error_message
from axiomforge.engine.ir import CompilerDiagnostic, PolicyIR
from axiomforge.engine.presets import normalize_policy_text
from axiomforge.engine.verifier import VerificationReport, verify_policy_ir


@dataclass(frozen=True)
class FaultConfig:
    inject_formalizer_fault: bool = False
    inject_primary_timeout: bool = False

    def any_active(self) -> bool:
        return self.inject_formalizer_fault or self.inject_primary_timeout

    def to_dict(self) -> dict[str, bool]:
        return {
            "inject_formalizer_fault": self.inject_formalizer_fault,
            "inject_primary_timeout": self.inject_primary_timeout,
        }


class EventBroker:
    """In-process asyncio pub/sub fan-out backing SSE streams per run_id."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[asyncio.Queue[dict[str, Any]]]] = defaultdict(list)

    def subscribe(self, run_id: str) -> asyncio.Queue[dict[str, Any]]:
        q: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        self._subscribers[run_id].append(q)
        return q

    def unsubscribe(self, run_id: str, q: asyncio.Queue[dict[str, Any]]) -> None:
        queues = self._subscribers.get(run_id)
        if queues and q in queues:
            queues.remove(q)
        if queues is not None and not queues:
            self._subscribers.pop(run_id, None)

    def publish(self, run_id: str, event: dict[str, Any]) -> None:
        for q in list(self._subscribers.get(run_id, [])):
            q.put_nowait(event)


class DagRunner:
    """Event-sourced 4-agent DAG runner persisted in SQLite WAL with SSE streaming & audit cache."""

    def __init__(
        self,
        db: AxiomDatabase,
        router: LLMRouter,
        broker: EventBroker,
        max_attempts: int = 3,
    ) -> None:
        self.db = db
        self.router = router
        self.broker = broker
        self.max_attempts = max_attempts
        self._tasks: dict[str, asyncio.Task[None]] = {}

    def _collect_secrets(self, byok: ByokConfig | None) -> list[str]:
        secrets = [self.router.settings.gemini_api_key, self.router.settings.groq_api_key]
        if byok and byok.api_key:
            secrets.append(byok.api_key)
        return [s for s in secrets if s]

    def _emit(self, run_id: str, event_type: str, payload: dict[str, Any]) -> int:
        payload_json = json.dumps(payload, sort_keys=True)
        seq = self.db.append_event(run_id, event_type, payload_json)
        self.broker.publish(
            run_id,
            {
                "seq": seq,
                "run_id": run_id,
                "event_type": event_type,
                "payload": payload,
            },
        )
        return seq

    async def await_run(self, run_id: str) -> None:
        task = self._tasks.get(run_id)
        if task is not None:
            await task

    async def start_audit_run(
        self,
        title: str,
        raw_text: str,
        preset_key: str | None = None,
        force_fresh: bool = False,
        fault_config: FaultConfig | None = None,
        byok: ByokConfig | None = None,
    ) -> dict[str, Any]:
        fc = fault_config or FaultConfig()
        canonical_text = normalize_policy_text(raw_text)
        content_hash = hashlib.sha256(canonical_text.encode("utf-8")).hexdigest()
        policy = self.db.create_policy(title=title, raw_text=canonical_text, preset_key=preset_key)

        bypass_cache = force_fresh or (byok is not None) or fc.any_active()
        cached = None if bypass_cache else self.db.get_audit_cache(content_hash)

        if cached is not None:
            snapshot = json.loads(cached["snapshot_json"])
            run = self.db.create_run(
                policy_id=policy["id"],
                mode="audit",
                content_hash=content_hash,
                cache_hit=True,
                fault_config_json=json.dumps(fc.to_dict()),
                original_run_id=cached["original_run_id"],
                original_created_at=cached["original_created_at"],
            )
            version = self.db.create_policy_version(
                policy_id=policy["id"],
                version_num=1,
                status=snapshot["status"],
                clauses_json=json.dumps(snapshot["clauses"]),
                ir_json=json.dumps(snapshot["ir"]),
                verification_json=json.dumps(snapshot["verification"]),
                redline_diff_json=None,
                certificate_json=(
                    json.dumps(snapshot["certificate"]) if snapshot.get("certificate") else None
                ),
            )
            for chk in snapshot.get("checkpoints", []):
                self.db.add_checkpoint(
                    run_id=run["id"],
                    node_name=chk["node_name"],
                    attempt=int(chk["attempt"]),
                    status=chk["status"],
                    input_json=chk["input_json"],
                    output_json=chk["output_json"],
                    provider=chk.get("provider"),
                    model=chk.get("model"),
                    latency_ms=float(chk.get("latency_ms", 0.0)),
                    prompt_tokens=int(chk.get("prompt_tokens", 0)),
                    completion_tokens=int(chk.get("completion_tokens", 0)),
                    error_detail=chk.get("error_detail"),
                )
            self.db.update_run(
                run_id=run["id"],
                status="completed",
                policy_version_id=version["id"],
                total_latency_ms=float(snapshot.get("total_latency_ms", 0.0)),
                total_tokens=int(snapshot.get("total_tokens", 0)),
                finished=True,
            )
            self._emit(
                run["id"],
                "verification_complete",
                {
                    "policy_version_id": version["id"],
                    "status": version["status"],
                    "total_defects": snapshot["verification"]["total_defects"],
                    "cache_hit": True,
                },
            )
            self._emit(
                run["id"],
                "run_completed",
                {
                    "run_id": run["id"],
                    "policy_id": policy["id"],
                    "policy_version_id": version["id"],
                    "status": "completed",
                    "cache_hit": True,
                    "original_run_id": cached["original_run_id"],
                    "original_created_at": cached["original_created_at"],
                },
            )
            return {
                "run_id": run["id"],
                "policy_id": policy["id"],
                "status": "completed",
                "cache_hit": True,
                "original_run_id": cached["original_run_id"],
                "original_created_at": cached["original_created_at"],
            }

        run = self.db.create_run(
            policy_id=policy["id"],
            mode="audit",
            content_hash=content_hash,
            cache_hit=False,
            fault_config_json=json.dumps(fc.to_dict()),
        )
        task = asyncio.create_task(
            self._execute_audit(
                run_id=run["id"],
                run_started_at=run["started_at"],
                policy_id=policy["id"],
                title=title,
                raw_text=canonical_text,
                content_hash=content_hash,
                allow_cache_write=not bypass_cache,
                fault_config=fc,
                byok=byok,
            )
        )
        self._tasks[run["id"]] = task
        task.add_done_callback(lambda _t, rid=run["id"]: self._tasks.pop(rid, None))
        return {
            "run_id": run["id"],
            "policy_id": policy["id"],
            "status": "running",
            "cache_hit": False,
            "original_run_id": None,
            "original_created_at": None,
        }

    async def _execute_audit(
        self,
        run_id: str,
        run_started_at: str,
        policy_id: str,
        title: str,
        raw_text: str,
        content_hash: str,
        allow_cache_write: bool,
        fault_config: FaultConfig,
        byok: ByokConfig | None,
    ) -> None:
        t0 = time.perf_counter_ns()
        total_tokens = 0
        secrets = self._collect_secrets(byok)

        try:
            # Node 1: ClauseExtractor
            self._emit(run_id, "node_started", {"node": "ClauseExtractor", "attempt": 1})
            extraction, ext_resp = await run_clause_extractor(
                self.router, title=title, raw_text=raw_text, byok=byok
            )
            total_tokens += ext_resp.prompt_tokens + ext_resp.completion_tokens
            if ext_resp.failover_used:
                self._emit(
                    run_id,
                    "provider_fallback",
                    {
                        "node": "ClauseExtractor",
                        "provider": ext_resp.provider,
                        "model": ext_resp.model,
                        "reason": ext_resp.failover_reason,
                    },
                )
            self.db.add_checkpoint(
                run_id=run_id,
                node_name="ClauseExtractor",
                attempt=1,
                status="completed",
                input_json=json.dumps({"title": title, "chars": len(raw_text)}),
                output_json=json.dumps(
                    {
                        "clause_count": len(extraction.clauses),
                        "field_count": len(extraction.fields),
                        "invariant_count": len(extraction.invariants),
                    }
                ),
                provider=ext_resp.provider,
                model=ext_resp.model,
                latency_ms=ext_resp.latency_ms,
                prompt_tokens=ext_resp.prompt_tokens,
                completion_tokens=ext_resp.completion_tokens,
            )
            self._emit(
                run_id,
                "node_completed",
                {
                    "node": "ClauseExtractor",
                    "attempt": 1,
                    "provider": ext_resp.provider,
                    "model": ext_resp.model,
                    "latency_ms": ext_resp.latency_ms,
                    "clause_count": len(extraction.clauses),
                },
            )

            # Node 2: Formalizer (bounded self-heal loop)
            compiled_ir: PolicyIR | None = None
            prior_diags: list[CompilerDiagnostic] = []
            for attempt in range(1, self.max_attempts + 1):
                self._emit(run_id, "node_started", {"node": "Formalizer", "attempt": attempt})
                candidate_ir, diags, f_resp = await run_formalizer_attempt(
                    self.router,
                    extraction=extraction,
                    raw_text=raw_text,
                    attempt=attempt,
                    prior_diagnostics=prior_diags or None,
                    byok=byok,
                    inject_formalizer_fault=fault_config.inject_formalizer_fault,
                    inject_primary_timeout=(fault_config.inject_primary_timeout and attempt == 1),
                )
                total_tokens += f_resp.prompt_tokens + f_resp.completion_tokens
                if f_resp.failover_used:
                    self._emit(
                        run_id,
                        "provider_fallback",
                        {
                            "node": "Formalizer",
                            "attempt": attempt,
                            "provider": f_resp.provider,
                            "model": f_resp.model,
                            "reason": f_resp.failover_reason,
                        },
                    )
                if candidate_ir is not None and not diags:
                    compiled_ir = candidate_ir
                    self.db.add_checkpoint(
                        run_id=run_id,
                        node_name="Formalizer",
                        attempt=attempt,
                        status="completed",
                        input_json=json.dumps({"attempt": attempt, "prior_diagnostics": len(prior_diags)}),
                        output_json=json.dumps({"rule_count": len(compiled_ir.rules)}),
                        provider=f_resp.provider,
                        model=f_resp.model,
                        latency_ms=f_resp.latency_ms,
                        prompt_tokens=f_resp.prompt_tokens,
                        completion_tokens=f_resp.completion_tokens,
                    )
                    self._emit(
                        run_id,
                        "node_completed",
                        {
                            "node": "Formalizer",
                            "attempt": attempt,
                            "provider": f_resp.provider,
                            "model": f_resp.model,
                            "latency_ms": f_resp.latency_ms,
                            "rule_count": len(compiled_ir.rules),
                        },
                    )
                    break

                prior_diags = diags
                diag_summary = sanitize_error_message(
                    "; ".join(f"{d.code}: {d.message}" for d in diags),
                    secrets,
                )
                self.db.add_checkpoint(
                    run_id=run_id,
                    node_name="Formalizer",
                    attempt=attempt,
                    status="retrying" if attempt < self.max_attempts else "failed",
                    input_json=json.dumps({"attempt": attempt}),
                    output_json=json.dumps({"diagnostics": [d.model_dump(mode="json") for d in diags]}),
                    provider=f_resp.provider,
                    model=f_resp.model,
                    latency_ms=f_resp.latency_ms,
                    prompt_tokens=f_resp.prompt_tokens,
                    completion_tokens=f_resp.completion_tokens,
                    error_detail=diag_summary,
                )
                if attempt < self.max_attempts:
                    self._emit(
                        run_id,
                        "node_retry",
                        {
                            "node": "Formalizer",
                            "attempt": attempt,
                            "diagnostic_count": len(diags),
                            "error_detail": diag_summary,
                        },
                    )

            if compiled_ir is None:
                raise RuntimeError(
                    f"Formalizer exhausted {self.max_attempts} attempts with {len(prior_diags)} diagnostics."
                )

            # Node 3: AdversarialVerifier (deterministic Z3 SMT)
            self._emit(run_id, "node_started", {"node": "AdversarialVerifier", "attempt": 1})
            report: VerificationReport = verify_policy_ir(compiled_ir)
            cert_dict: dict[str, Any] | None = None
            if report.is_certified_safe:
                cert = mint_formal_certificate(
                    policy_id=policy_id,
                    policy_version_id="pending",
                    ir=compiled_ir,
                    before_report=report,
                    after_report=report,
                    redline_diffs=[],
                )
                cert_dict = cert.model_dump(mode="json")

            version = self.db.create_policy_version(
                policy_id=policy_id,
                version_num=self.db.next_version_num(policy_id),
                status=report.status,
                clauses_json=json.dumps([c.model_dump(mode="json") for c in compiled_ir.clauses]),
                ir_json=json.dumps(compiled_ir.model_dump(mode="json")),
                verification_json=json.dumps(report.model_dump(mode="json")),
                redline_diff_json=None,
                certificate_json=None,
            )
            if cert_dict is not None:
                cert_dict["policy_version_id"] = version["id"]
                with self.db._connect() as conn:
                    conn.execute(
                        "UPDATE policy_versions SET certificate_json = ? WHERE id = ?",
                        (json.dumps(cert_dict), version["id"]),
                    )

            self.db.add_checkpoint(
                run_id=run_id,
                node_name="AdversarialVerifier",
                attempt=1,
                status="completed",
                input_json=json.dumps({"rule_count": len(compiled_ir.rules)}),
                output_json=json.dumps(
                    {
                        "status": report.status,
                        "total_defects": report.total_defects,
                        "contradictions": len(report.contradictions),
                        "coverage_gaps": len(report.coverage_gaps),
                        "shadowed_rules": len(report.shadowed_rules),
                        "invariant_breaches": len(report.invariant_breaches),
                    }
                ),
                provider="z3-smt",
                model=f"z3-{report.solver_version}",
                latency_ms=report.solver_latency_ms,
            )
            self._emit(
                run_id,
                "verification_complete",
                {
                    "policy_version_id": version["id"],
                    "status": report.status,
                    "total_defects": report.total_defects,
                    "cache_hit": False,
                },
            )

            total_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
            self.db.update_run(
                run_id=run_id,
                status="completed",
                policy_version_id=version["id"],
                total_latency_ms=total_ms,
                total_tokens=total_tokens,
                finished=True,
            )

            if allow_cache_write:
                snapshot = {
                    "status": report.status,
                    "clauses": [c.model_dump(mode="json") for c in compiled_ir.clauses],
                    "ir": compiled_ir.model_dump(mode="json"),
                    "verification": report.model_dump(mode="json"),
                    "certificate": cert_dict,
                    "checkpoints": self.db.list_checkpoints(run_id),
                    "total_latency_ms": total_ms,
                    "total_tokens": total_tokens,
                }
                self.db.put_audit_cache(
                    content_hash=content_hash,
                    snapshot_json=json.dumps(snapshot),
                    original_run_id=run_id,
                    original_created_at=run_started_at,
                )

            self._emit(
                run_id,
                "run_completed",
                {
                    "run_id": run_id,
                    "policy_id": policy_id,
                    "policy_version_id": version["id"],
                    "status": "completed",
                    "cache_hit": False,
                    "original_run_id": None,
                    "original_created_at": None,
                },
            )
        except Exception as exc:
            err_msg = sanitize_error_message(str(exc), secrets)
            total_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
            self.db.update_run(
                run_id=run_id,
                status="failed",
                total_latency_ms=total_ms,
                total_tokens=total_tokens,
                error_detail=err_msg,
                finished=True,
            )
            self._emit(run_id, "run_failed", {"run_id": run_id, "error_detail": err_msg})

    async def start_repair_run(
        self,
        policy_version_id: str,
        inject_primary_timeout: bool = False,
        byok: ByokConfig | None = None,
    ) -> dict[str, Any]:
        src_version = self.db.get_policy_version(policy_version_id)
        if src_version is None:
            raise KeyError(f"Unknown policy_version_id: {policy_version_id}")
        policy = self.db.get_policy(src_version["policy_id"])
        if policy is None:
            raise KeyError(f"Unknown policy: {src_version['policy_id']}")

        fc = FaultConfig(inject_primary_timeout=inject_primary_timeout)
        run = self.db.create_run(
            policy_id=policy["id"],
            mode="repair",
            content_hash=hashlib.sha256(src_version["ir_json"].encode("utf-8")).hexdigest(),
            cache_hit=False,
            fault_config_json=json.dumps(fc.to_dict()),
        )
        task = asyncio.create_task(
            self._execute_repair(
                run_id=run["id"],
                policy_id=policy["id"],
                raw_text=policy["raw_text"],
                src_version=src_version,
                fault_config=fc,
                byok=byok,
            )
        )
        self._tasks[run["id"]] = task
        task.add_done_callback(lambda _t, rid=run["id"]: self._tasks.pop(rid, None))
        return {
            "run_id": run["id"],
            "policy_id": policy["id"],
            "status": "running",
            "cache_hit": False,
            "original_run_id": None,
            "original_created_at": None,
        }

    async def _execute_repair(
        self,
        run_id: str,
        policy_id: str,
        raw_text: str,
        src_version: dict[str, Any],
        fault_config: FaultConfig,
        byok: ByokConfig | None,
    ) -> None:
        t0 = time.perf_counter_ns()
        total_tokens = 0
        secrets = self._collect_secrets(byok)

        try:
            base_ir = PolicyIR.model_validate_json(src_version["ir_json"])
            base_report = VerificationReport.model_validate_json(src_version["verification_json"])

            working_ir = base_ir
            working_report = base_report
            prior_diags: list[CompilerDiagnostic] = []
            certified_ir: PolicyIR | None = None
            certified_report: VerificationReport | None = None
            certified_diffs: list[ClauseRedlineDiff] = []

            for attempt in range(1, self.max_attempts + 1):
                self._emit(run_id, "node_started", {"node": "PolicyMediator", "attempt": attempt})
                cand_ir, diffs, diags, m_resp = await run_policy_mediator_attempt(
                    self.router,
                    current_ir=working_ir,
                    current_report=working_report,
                    raw_text=raw_text,
                    attempt=attempt,
                    prior_diagnostics=prior_diags or None,
                    byok=byok,
                    inject_primary_timeout=(fault_config.inject_primary_timeout and attempt == 1),
                )
                total_tokens += m_resp.prompt_tokens + m_resp.completion_tokens
                if m_resp.failover_used:
                    self._emit(
                        run_id,
                        "provider_fallback",
                        {
                            "node": "PolicyMediator",
                            "attempt": attempt,
                            "provider": m_resp.provider,
                            "model": m_resp.model,
                            "reason": m_resp.failover_reason,
                        },
                    )

                if cand_ir is not None and not diags:
                    cand_report = verify_policy_ir(cand_ir)
                    if cand_report.is_certified_safe:
                        certified_ir = cand_ir
                        certified_report = cand_report
                        certified_diffs = diffs
                        self.db.add_checkpoint(
                            run_id=run_id,
                            node_name="PolicyMediator",
                            attempt=attempt,
                            status="completed",
                            input_json=json.dumps({"attempt": attempt}),
                            output_json=json.dumps(
                                {"status": "CERTIFIED_SAFE", "redline_count": len(diffs)}
                            ),
                            provider=m_resp.provider,
                            model=m_resp.model,
                            latency_ms=m_resp.latency_ms,
                            prompt_tokens=m_resp.prompt_tokens,
                            completion_tokens=m_resp.completion_tokens,
                        )
                        self._emit(
                            run_id,
                            "node_completed",
                            {
                                "node": "PolicyMediator",
                                "attempt": attempt,
                                "provider": m_resp.provider,
                                "model": m_resp.model,
                                "latency_ms": m_resp.latency_ms,
                                "redline_count": len(diffs),
                            },
                        )
                        break

                    working_ir = cand_ir
                    working_report = cand_report
                    prior_diags = []
                    err_summary = (
                        f"Z3 rejected candidate: {len(cand_report.contradictions)} contradictions, "
                        f"{len(cand_report.coverage_gaps)} coverage_gaps, "
                        f"{len(cand_report.shadowed_rules)} shadowed_rules, "
                        f"{len(cand_report.invariant_breaches)} invariant_breaches remaining."
                    )
                else:
                    prior_diags = diags
                    err_summary = sanitize_error_message(
                        "; ".join(f"{d.code}: {d.message}" for d in diags),
                        secrets,
                    )

                self.db.add_checkpoint(
                    run_id=run_id,
                    node_name="PolicyMediator",
                    attempt=attempt,
                    status="retrying" if attempt < self.max_attempts else "failed",
                    input_json=json.dumps({"attempt": attempt}),
                    output_json=json.dumps({"remaining_defects": working_report.total_defects}),
                    provider=m_resp.provider,
                    model=m_resp.model,
                    latency_ms=m_resp.latency_ms,
                    prompt_tokens=m_resp.prompt_tokens,
                    completion_tokens=m_resp.completion_tokens,
                    error_detail=err_summary,
                )
                if attempt < self.max_attempts:
                    self._emit(
                        run_id,
                        "node_retry",
                        {
                            "node": "PolicyMediator",
                            "attempt": attempt,
                            "error_detail": err_summary,
                        },
                    )

            if certified_ir is None or certified_report is None:
                raise RuntimeError(
                    f"PolicyMediator exhausted {self.max_attempts} attempts without reaching CERTIFIED_SAFE "
                    f"({working_report.total_defects} defect(s) remaining)."
                )

            cert = mint_formal_certificate(
                policy_id=policy_id,
                policy_version_id="pending",
                ir=certified_ir,
                before_report=base_report,
                after_report=certified_report,
                redline_diffs=certified_diffs,
            )
            cert_dict = cert.model_dump(mode="json")

            version = self.db.create_policy_version(
                policy_id=policy_id,
                version_num=self.db.next_version_num(policy_id),
                status="CERTIFIED_SAFE",
                clauses_json=json.dumps([c.model_dump(mode="json") for c in certified_ir.clauses]),
                ir_json=json.dumps(certified_ir.model_dump(mode="json")),
                verification_json=json.dumps(certified_report.model_dump(mode="json")),
                redline_diff_json=json.dumps([d.model_dump(mode="json") for d in certified_diffs]),
                certificate_json=None,
            )
            cert_dict["policy_version_id"] = version["id"]
            with self.db._connect() as conn:
                conn.execute(
                    "UPDATE policy_versions SET certificate_json = ? WHERE id = ?",
                    (json.dumps(cert_dict), version["id"]),
                )

            self._emit(
                run_id,
                "verification_complete",
                {
                    "policy_version_id": version["id"],
                    "status": "CERTIFIED_SAFE",
                    "total_defects": 0,
                    "cache_hit": False,
                },
            )
            total_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
            self.db.update_run(
                run_id=run_id,
                status="completed",
                policy_version_id=version["id"],
                total_latency_ms=total_ms,
                total_tokens=total_tokens,
                finished=True,
            )
            self._emit(
                run_id,
                "run_completed",
                {
                    "run_id": run_id,
                    "policy_id": policy_id,
                    "policy_version_id": version["id"],
                    "status": "completed",
                    "cache_hit": False,
                    "original_run_id": None,
                    "original_created_at": None,
                },
            )
        except Exception as exc:
            err_msg = sanitize_error_message(str(exc), secrets)
            total_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
            self.db.update_run(
                run_id=run_id,
                status="failed",
                total_latency_ms=total_ms,
                total_tokens=total_tokens,
                error_detail=err_msg,
                finished=True,
            )
            self._emit(run_id, "run_failed", {"run_id": run_id, "error_detail": err_msg})
