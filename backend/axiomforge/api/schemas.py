# backend/axiomforge/api/schemas.py
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from axiomforge.api.agents import ClauseRedlineDiff, FormalProofCertificate
from axiomforge.engine.evaluator import DecisionResult
from axiomforge.engine.ir import AtomicClause, PolicyIR
from axiomforge.engine.presets import PolicyPreset
from axiomforge.engine.verifier import VerificationReport


class ProvidersStatusDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    gemini_configured: bool
    groq_configured: bool


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"] = "ok"
    z3_version: str
    db_ready: bool
    providers: ProvidersStatusDTO
    cache_entries: int


class PresetsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    presets: list[PolicyPreset]


class AuditRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    preset_key: str | None = None
    title: str | None = None
    policy_text: str | None = None
    force_fresh: bool = False
    inject_formalizer_fault: bool = False
    inject_primary_timeout: bool = False

    @model_validator(mode="after")
    def _check_input_present(self) -> AuditRunRequest:
        has_preset = bool(self.preset_key and self.preset_key.strip())
        has_text = bool(self.policy_text and self.policy_text.strip())
        if not has_preset and not has_text:
            raise ValueError("Provide either preset_key or non-empty policy_text")
        return self


class RepairRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_version_id: str = Field(min_length=1)
    inject_primary_timeout: bool = False


class RunStartResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    policy_id: str
    status: Literal["running", "completed", "failed"]
    cache_hit: bool = False
    original_run_id: str | None = None
    original_created_at: str | None = None


class RunCheckpointDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    node_name: str
    attempt: int
    status: str
    input_data: dict[str, Any]
    output_data: dict[str, Any]
    provider: str | None = None
    model: str | None = None
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int
    error_detail: str | None = None
    created_at: str


class PolicyVersionDetailDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    policy_id: str
    version_num: int
    status: Literal["CERTIFIED_SAFE", "UNSAFE"]
    raw_text: str
    clauses: list[AtomicClause]
    ir: PolicyIR
    verification: VerificationReport
    redline_diffs: list[ClauseRedlineDiff] = Field(default_factory=list)
    certificate: FormalProofCertificate | None = None
    created_at: str


class RunDetailDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    policy_id: str
    policy_version_id: str | None = None
    mode: Literal["audit", "repair"]
    status: Literal["running", "completed", "failed"]
    cache_hit: bool
    original_run_id: str | None = None
    original_created_at: str | None = None
    total_latency_ms: float
    total_tokens: int
    error_detail: str | None = None
    started_at: str
    finished_at: str | None = None
    checkpoints: list[RunCheckpointDTO] = Field(default_factory=list)
    policy_version: PolicyVersionDetailDTO | None = None


class DecisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version_id: str | None = None
    payload: dict[str, Any]


class AblationCaseInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str = Field(min_length=1)
    payload: dict[str, Any]


class AblationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version_id: str | None = None
    cases: list[AblationCaseInput] | None = None


class RawLlmOutcomeDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decision: str | None = None
    reasoning: str = ""
    latency_ms: float
    provider: str | None = None
    model: str | None = None
    error: str | None = None


class AblationCaseResultDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    label: str
    payload: dict[str, Any]
    raw_llm: RawLlmOutcomeDTO
    z3_engine: DecisionResult
    agrees: bool
    speedup_ratio: float | None = None


class AblationSummaryDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_cases: int
    agreement_count: int
    raw_llm_errors: int
    avg_raw_latency_ms: float
    avg_z3_latency_ms: float
    avg_speedup_ratio: float | None = None


class AblationResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    policy_id: str
    policy_version_id: str
    results: list[AblationCaseResultDTO]
    summary: AblationSummaryDTO
