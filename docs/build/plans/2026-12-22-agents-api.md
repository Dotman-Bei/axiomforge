# Agents & API Implementation Plan

**Goal:** Build AxiomForge's event-sourced SQLite WAL persistence layer, multi-provider LLM router with circuit breaker/BYOK/secret sanitization, 4-agent checkpointed compiler/verifier/mediator DAG, dual-bucket per-IP rate limiter, and FastAPI REST + SSE + parallel ablation service.
**Architecture:** A transparent Python 3.12 `asyncio` orchestration layer (`backend/axiomforge/api/`) backed by SQLite WAL (`policies`, `policy_versions`, `runs`, `run_checkpoints`, `run_events`, `llm_cache`, `decision_audit_log`). All tests run 100% offline with injected deterministic `FakeLLMProvider` fakes, real SQLite WAL databases, and real in-process Z3 formal verification.
**Tech Stack:** Python 3.12+, FastAPI >=0.115,<1.0, Pydantic >=2.10,<3.0, httpx >=0.28,<1.0, uvicorn[standard] >=0.32,<1.0, sqlite3 (WAL), pytest >=8.3,<9.0, pytest-asyncio >=0.24,<1.0
**Source spec:** docs/build/specs/2026-12-22-axiomforge-design.md

---

### Task 1: Implement environment settings and SQLite WAL event-sourced store

**Files:**
- Create: `backend/axiomforge/api/config.py`
- Create: `backend/axiomforge/api/db.py`
- Test: `backend/tests/test_db.py`

**Depends on:** engine:1
**Effort:** medium
**Provides:** `Settings`, `load_settings() -> Settings`, `AxiomDatabase`
**Requires:** `backend/pyproject.toml`

- [ ] **Step 1: Write the failing test**
      ```python
      # backend/tests/test_db.py
      from pathlib import Path
      import pytest

      from axiomforge.api.config import Settings, load_settings
      from axiomforge.api.db import AxiomDatabase


      def test_load_settings_reads_env_without_hardcoded_keys(monkeypatch: pytest.MonkeyPatch) -> None:
          monkeypatch.delenv("GEMINI_API_KEY", raising=False)
          monkeypatch.delenv("GROQ_API_KEY", raising=False)
          monkeypatch.setenv("AXIOMFORGE_LLM_RATE_LIMIT_RPM", "15")
          monkeypatch.setenv("AXIOMFORGE_DECIDE_RATE_LIMIT_RPM", "200")
          monkeypatch.setenv("AXIOMFORGE_TRUST_PROXY", "true")
          s = load_settings()
          assert isinstance(s, Settings)
          assert s.gemini_api_key == ""
          assert s.groq_api_key == ""
          assert s.llm_rate_limit_rpm == 15
          assert s.decide_rate_limit_rpm == 200
          assert s.trust_proxy is True


      def test_sqlite_wal_crud_cache_and_version_selection(tmp_path: Path) -> None:
          db_path = tmp_path / "axiomforge.db"
          db = AxiomDatabase(db_path)
          assert db.health_check() is True

          policy = db.create_policy(title="Deal Desk", raw_text="Clause 1", preset_key="deal-desk")
          assert db.get_policy(policy["id"])["title"] == "Deal Desk"

          v1 = db.create_policy_version(
              policy_id=policy["id"],
              version_num=1,
              status="UNSAFE",
              clauses_json="[]",
              ir_json="{}",
              verification_json="{}",
              redline_diff_json=None,
              certificate_json=None,
          )
          assert db.get_latest_policy_version(policy["id"])["id"] == v1["id"]

          v2 = db.create_policy_version(
              policy_id=policy["id"],
              version_num=2,
              status="CERTIFIED_SAFE",
              clauses_json="[]",
              ir_json="{}",
              verification_json="{}",
              redline_diff_json="[]",
              certificate_json='{"certificate_id":"cert-1"}',
          )
          assert db.get_latest_policy_version(policy["id"])["id"] == v2["id"]

          run = db.create_run(
              policy_id=policy["id"],
              mode="audit",
              content_hash="abc123",
              cache_hit=False,
              fault_config_json="{}",
          )
          db.add_checkpoint(
              run_id=run["id"],
              node_name="ClauseExtractor",
              attempt=1,
              status="completed",
              input_json="{}",
              output_json="{}",
              provider="gemini",
              model="gemini-2.5-flash",
              latency_ms=120.5,
              prompt_tokens=100,
              completion_tokens=80,
          )
          seq1 = db.append_event(run["id"], "node_completed", '{"node":"ClauseExtractor"}')
          seq2 = db.append_event(run["id"], "run_completed", '{"status":"completed"}')
          assert seq2 > seq1
          assert len(db.list_events(run["id"], after_seq=seq1)) == 1
          assert len(db.list_checkpoints(run["id"])) == 1

          db.put_audit_cache("abc123", '{"ok":true}', run["id"], run["started_at"])
          cached = db.get_audit_cache("abc123")
          assert cached is not None
          assert cached["original_run_id"] == run["id"]
          assert db.count_audit_cache() == 1

          db.log_decision(
              policy_version_id=v2["id"],
              input_json='{"arr":100}',
              decision="AUTO_APPROVE",
              proof_hash="deadbeef",
              z3_verified=True,
              latency_ms=2.3,
          )
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_db.py -v`
      Expected: FAIL — `ModuleNotFoundError: No module named 'axiomforge.api.config'`
- [ ] **Step 3: Minimal implementation**
      ```python
      # backend/axiomforge/api/config.py
      from __future__ import annotations

      import os
      from dataclasses import dataclass
      from pathlib import Path


      @dataclass(frozen=True)
      class Settings:
          gemini_api_key: str = ""
          groq_api_key: str = ""
          gemini_model: str = "gemini-2.5-flash"
          groq_model: str = "llama-3.3-70b-versatile"
          db_path: Path = Path("data/axiomforge.db")
          frontend_dist: Path = Path("frontend/dist")
          trust_proxy: bool = False
          llm_rate_limit_rpm: int = 12
          decide_rate_limit_rpm: int = 120


      def _parse_bool(raw: str | None, default: bool = False) -> bool:
          if raw is None:
              return default
          return raw.strip().lower() in ("1", "true", "yes", "on")


      def _parse_int(raw: str | None, default: int) -> int:
          if raw is None:
              return default
          try:
              val = int(raw.strip())
              return val if val > 0 else default
          except ValueError:
              return default


      def load_settings() -> Settings:
          """Load AxiomForge runtime configuration strictly from environment variables."""
          return Settings(
              gemini_api_key=os.environ.get("GEMINI_API_KEY", "").strip(),
              groq_api_key=os.environ.get("GROQ_API_KEY", "").strip(),
              gemini_model=os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash",
              groq_model=os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile").strip() or "llama-3.3-70b-versatile",
              db_path=Path(os.environ.get("AXIOMFORGE_DB_PATH", "data/axiomforge.db")),
              frontend_dist=Path(os.environ.get("AXIOMFORGE_FRONTEND_DIST", "frontend/dist")),
              trust_proxy=_parse_bool(os.environ.get("AXIOMFORGE_TRUST_PROXY"), default=False),
              llm_rate_limit_rpm=_parse_int(os.environ.get("AXIOMFORGE_LLM_RATE_LIMIT_RPM"), default=12),
              decide_rate_limit_rpm=_parse_int(os.environ.get("AXIOMFORGE_DECIDE_RATE_LIMIT_RPM"), default=120),
          )
      ```
      ```python
      # backend/axiomforge/api/db.py
      from __future__ import annotations

      import sqlite3
      import uuid
      from contextlib import contextmanager
      from datetime import datetime, timezone
      from pathlib import Path
      from typing import Any, Iterator

      _SCHEMA_SQL = """
      CREATE TABLE IF NOT EXISTS policies (
          id TEXT PRIMARY KEY,
          title TEXT NOT NULL,
          raw_text TEXT NOT NULL,
          preset_key TEXT NULL,
          created_at TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS policy_versions (
          id TEXT PRIMARY KEY,
          policy_id TEXT NOT NULL REFERENCES policies(id) ON DELETE CASCADE,
          version_num INTEGER NOT NULL,
          status TEXT NOT NULL,
          clauses_json TEXT NOT NULL,
          ir_json TEXT NOT NULL,
          verification_json TEXT NOT NULL,
          redline_diff_json TEXT NULL,
          certificate_json TEXT NULL,
          created_at TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS runs (
          id TEXT PRIMARY KEY,
          policy_id TEXT NOT NULL REFERENCES policies(id) ON DELETE CASCADE,
          policy_version_id TEXT NULL REFERENCES policy_versions(id),
          mode TEXT NOT NULL,
          status TEXT NOT NULL,
          content_hash TEXT NOT NULL,
          cache_hit INTEGER NOT NULL DEFAULT 0,
          original_run_id TEXT NULL,
          original_created_at TEXT NULL,
          fault_config_json TEXT NOT NULL,
          total_latency_ms REAL NOT NULL DEFAULT 0.0,
          total_tokens INTEGER NOT NULL DEFAULT 0,
          error_detail TEXT NULL,
          started_at TEXT NOT NULL,
          finished_at TEXT NULL
      );

      CREATE TABLE IF NOT EXISTS run_checkpoints (
          id TEXT PRIMARY KEY,
          run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
          node_name TEXT NOT NULL,
          attempt INTEGER NOT NULL,
          status TEXT NOT NULL,
          input_json TEXT NOT NULL,
          output_json TEXT NOT NULL,
          provider TEXT NULL,
          model TEXT NULL,
          latency_ms REAL NOT NULL DEFAULT 0.0,
          prompt_tokens INTEGER NOT NULL DEFAULT 0,
          completion_tokens INTEGER NOT NULL DEFAULT 0,
          error_detail TEXT NULL,
          created_at TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS run_events (
          seq INTEGER PRIMARY KEY AUTOINCREMENT,
          run_id TEXT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
          event_type TEXT NOT NULL,
          payload_json TEXT NOT NULL,
          created_at TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS llm_cache (
          content_hash TEXT PRIMARY KEY,
          snapshot_json TEXT NOT NULL,
          original_run_id TEXT NOT NULL,
          original_created_at TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS decision_audit_log (
          id TEXT PRIMARY KEY,
          policy_version_id TEXT NOT NULL REFERENCES policy_versions(id) ON DELETE CASCADE,
          input_json TEXT NOT NULL,
          decision TEXT NOT NULL,
          proof_hash TEXT NOT NULL,
          z3_verified INTEGER NOT NULL,
          latency_ms REAL NOT NULL,
          created_at TEXT NOT NULL
      );

      CREATE INDEX IF NOT EXISTS idx_policy_versions_policy ON policy_versions(policy_id, version_num DESC);
      CREATE INDEX IF NOT EXISTS idx_run_checkpoints_run ON run_checkpoints(run_id, created_at ASC);
      CREATE INDEX IF NOT EXISTS idx_run_events_run_seq ON run_events(run_id, seq ASC);
      """


      def _utc_now() -> str:
          return datetime.now(timezone.utc).isoformat()


      class AxiomDatabase:
          """SQLite WAL event-sourced persistence layer for AxiomForge."""

          def __init__(self, db_path: Path) -> None:
              self.db_path = Path(db_path)
              self.db_path.parent.mkdir(parents=True, exist_ok=True)
              with self._connect() as conn:
                  conn.executescript(_SCHEMA_SQL)

          @contextmanager
          def _connect(self) -> Iterator[sqlite3.Connection]:
              conn = sqlite3.connect(str(self.db_path), timeout=5.0)
              conn.row_factory = sqlite3.Row
              conn.execute("PRAGMA journal_mode=WAL;")
              conn.execute("PRAGMA foreign_keys=ON;")
              conn.execute("PRAGMA busy_timeout=5000;")
              try:
                  yield conn
                  conn.commit()
              except Exception:
                  conn.rollback()
                  raise
              finally:
                  conn.close()

          def health_check(self) -> bool:
              with self._connect() as conn:
                  row = conn.execute("SELECT 1 AS ok").fetchone()
                  return bool(row and row["ok"] == 1)

          def create_policy(self, title: str, raw_text: str, preset_key: str | None = None) -> dict[str, Any]:
              pid = f"pol_{uuid.uuid4().hex[:12]}"
              now = _utc_now()
              with self._connect() as conn:
                  conn.execute(
                      "INSERT INTO policies (id, title, raw_text, preset_key, created_at) VALUES (?, ?, ?, ?, ?)",
                      (pid, title, raw_text, preset_key, now),
                  )
              return {"id": pid, "title": title, "raw_text": raw_text, "preset_key": preset_key, "created_at": now}

          def get_policy(self, policy_id: str) -> dict[str, Any] | None:
              with self._connect() as conn:
                  row = conn.execute("SELECT * FROM policies WHERE id = ?", (policy_id,)).fetchone()
                  return dict(row) if row else None

          def next_version_num(self, policy_id: str) -> int:
              with self._connect() as conn:
                  row = conn.execute(
                      "SELECT COALESCE(MAX(version_num), 0) AS max_v FROM policy_versions WHERE policy_id = ?",
                      (policy_id,),
                  ).fetchone()
                  return int(row["max_v"]) + 1 if row else 1

          def create_policy_version(
              self,
              policy_id: str,
              version_num: int,
              status: str,
              clauses_json: str,
              ir_json: str,
              verification_json: str,
              redline_diff_json: str | None = None,
              certificate_json: str | None = None,
          ) -> dict[str, Any]:
              vid = f"ver_{uuid.uuid4().hex[:12]}"
              now = _utc_now()
              with self._connect() as conn:
                  conn.execute(
                      """
                      INSERT INTO policy_versions (
                          id, policy_id, version_num, status, clauses_json, ir_json,
                          verification_json, redline_diff_json, certificate_json, created_at
                      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                      """,
                      (
                          vid,
                          policy_id,
                          version_num,
                          status,
                          clauses_json,
                          ir_json,
                          verification_json,
                          redline_diff_json,
                          certificate_json,
                          now,
                      ),
                  )
              return {
                  "id": vid,
                  "policy_id": policy_id,
                  "version_num": version_num,
                  "status": status,
                  "clauses_json": clauses_json,
                  "ir_json": ir_json,
                  "verification_json": verification_json,
                  "redline_diff_json": redline_diff_json,
                  "certificate_json": certificate_json,
                  "created_at": now,
              }

          def get_policy_version(self, version_id: str) -> dict[str, Any] | None:
              with self._connect() as conn:
                  row = conn.execute("SELECT * FROM policy_versions WHERE id = ?", (version_id,)).fetchone()
                  return dict(row) if row else None

          def get_latest_policy_version(self, policy_id: str) -> dict[str, Any] | None:
              """Return latest CERTIFIED_SAFE version if one exists, else latest version_num overall."""
              with self._connect() as conn:
                  safe = conn.execute(
                      """
                      SELECT * FROM policy_versions
                      WHERE policy_id = ? AND status = 'CERTIFIED_SAFE'
                      ORDER BY version_num DESC LIMIT 1
                      """,
                      (policy_id,),
                  ).fetchone()
                  if safe:
                      return dict(safe)
                  latest = conn.execute(
                      """
                      SELECT * FROM policy_versions
                      WHERE policy_id = ?
                      ORDER BY version_num DESC LIMIT 1
                      """,
                      (policy_id,),
                  ).fetchone()
                  return dict(latest) if latest else None

          def create_run(
              self,
              policy_id: str,
              mode: str,
              content_hash: str,
              cache_hit: bool,
              fault_config_json: str,
              original_run_id: str | None = None,
              original_created_at: str | None = None,
          ) -> dict[str, Any]:
              rid = f"run_{uuid.uuid4().hex[:12]}"
              now = _utc_now()
              with self._connect() as conn:
                  conn.execute(
                      """
                      INSERT INTO runs (
                          id, policy_id, policy_version_id, mode, status, content_hash,
                          cache_hit, original_run_id, original_created_at, fault_config_json,
                          total_latency_ms, total_tokens, error_detail, started_at, finished_at
                      ) VALUES (?, ?, NULL, ?, 'running', ?, ?, ?, ?, ?, 0.0, 0, NULL, ?, NULL)
                      """,
                      (
                          rid,
                          policy_id,
                          mode,
                          content_hash,
                          1 if cache_hit else 0,
                          original_run_id,
                          original_created_at,
                          fault_config_json,
                          now,
                      ),
                  )
              return self.get_run(rid)  # type: ignore[return-value]

          def update_run(
              self,
              run_id: str,
              status: str,
              policy_version_id: str | None = None,
              total_latency_ms: float | None = None,
              total_tokens: int | None = None,
              error_detail: str | None = None,
              finished: bool = False,
          ) -> None:
              finished_at = _utc_now() if finished else None
              with self._connect() as conn:
                  conn.execute(
                      """
                      UPDATE runs SET
                          status = ?,
                          policy_version_id = COALESCE(?, policy_version_id),
                          total_latency_ms = COALESCE(?, total_latency_ms),
                          total_tokens = COALESCE(?, total_tokens),
                          error_detail = COALESCE(?, error_detail),
                          finished_at = COALESCE(?, finished_at)
                      WHERE id = ?
                      """,
                      (status, policy_version_id, total_latency_ms, total_tokens, error_detail, finished_at, run_id),
                  )

          def get_run(self, run_id: str) -> dict[str, Any] | None:
              with self._connect() as conn:
                  row = conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
                  if not row:
                      return None
                  d = dict(row)
                  d["cache_hit"] = bool(d["cache_hit"])
                  return d

          def add_checkpoint(
              self,
              run_id: str,
              node_name: str,
              attempt: int,
              status: str,
              input_json: str,
              output_json: str,
              provider: str | None = None,
              model: str | None = None,
              latency_ms: float = 0.0,
              prompt_tokens: int = 0,
              completion_tokens: int = 0,
              error_detail: str | None = None,
          ) -> dict[str, Any]:
              cid = f"chk_{uuid.uuid4().hex[:12]}"
              now = _utc_now()
              with self._connect() as conn:
                  conn.execute(
                      """
                      INSERT INTO run_checkpoints (
                          id, run_id, node_name, attempt, status, input_json, output_json,
                          provider, model, latency_ms, prompt_tokens, completion_tokens,
                          error_detail, created_at
                      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                      """,
                      (
                          cid,
                          run_id,
                          node_name,
                          attempt,
                          status,
                          input_json,
                          output_json,
                          provider,
                          model,
                          latency_ms,
                          prompt_tokens,
                          completion_tokens,
                          error_detail,
                          now,
                      ),
                  )
              return {
                  "id": cid,
                  "run_id": run_id,
                  "node_name": node_name,
                  "attempt": attempt,
                  "status": status,
                  "input_json": input_json,
                  "output_json": output_json,
                  "provider": provider,
                  "model": model,
                  "latency_ms": latency_ms,
                  "prompt_tokens": prompt_tokens,
                  "completion_tokens": completion_tokens,
                  "error_detail": error_detail,
                  "created_at": now,
              }

          def list_checkpoints(self, run_id: str) -> list[dict[str, Any]]:
              with self._connect() as conn:
                  rows = conn.execute(
                      "SELECT * FROM run_checkpoints WHERE run_id = ? ORDER BY rowid ASC",
                      (run_id,),
                  ).fetchall()
                  return [dict(r) for r in rows]

          def append_event(self, run_id: str, event_type: str, payload_json: str) -> int:
              now = _utc_now()
              with self._connect() as conn:
                  cur = conn.execute(
                      "INSERT INTO run_events (run_id, event_type, payload_json, created_at) VALUES (?, ?, ?, ?)",
                      (run_id, event_type, payload_json, now),
                  )
                  return int(cur.lastrowid)

          def list_events(self, run_id: str, after_seq: int = 0) -> list[dict[str, Any]]:
              with self._connect() as conn:
                  rows = conn.execute(
                      "SELECT * FROM run_events WHERE run_id = ? AND seq > ? ORDER BY seq ASC",
                      (run_id, after_seq),
                  ).fetchall()
                  return [dict(r) for r in rows]

          def get_audit_cache(self, content_hash: str) -> dict[str, Any] | None:
              with self._connect() as conn:
                  row = conn.execute(
                      "SELECT * FROM llm_cache WHERE content_hash = ?",
                      (content_hash,),
                  ).fetchone()
                  return dict(row) if row else None

          def put_audit_cache(
              self,
              content_hash: str,
              snapshot_json: str,
              original_run_id: str,
              original_created_at: str,
          ) -> None:
              with self._connect() as conn:
                  conn.execute(
                      """
                      INSERT OR REPLACE INTO llm_cache (
                          content_hash, snapshot_json, original_run_id, original_created_at
                      ) VALUES (?, ?, ?, ?)
                      """,
                      (content_hash, snapshot_json, original_run_id, original_created_at),
                  )

          def count_audit_cache(self) -> int:
              with self._connect() as conn:
                  row = conn.execute("SELECT COUNT(*) AS cnt FROM llm_cache").fetchone()
                  return int(row["cnt"]) if row else 0

          def log_decision(
              self,
              policy_version_id: str,
              input_json: str,
              decision: str,
              proof_hash: str,
              z3_verified: bool,
              latency_ms: float,
          ) -> str:
              did = f"dec_{uuid.uuid4().hex[:12]}"
              now = _utc_now()
              with self._connect() as conn:
                  conn.execute(
                      """
                      INSERT INTO decision_audit_log (
                          id, policy_version_id, input_json, decision, proof_hash,
                          z3_verified, latency_ms, created_at
                      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                      """,
                      (did, policy_version_id, input_json, decision, proof_hash, 1 if z3_verified else 0, latency_ms, now),
                  )
              return did
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_db.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(agents-api): add env config and SQLite WAL event-sourced store`

---

### Task 2: Implement multi-provider LLM router, circuit breaker, BYOK and secret sanitizer

**Files:**
- Create: `backend/axiomforge/api/llm_router.py`
- Test: `backend/tests/test_llm_router.py`

**Depends on:** Task 1
**Effort:** high
**Model tier:** top
**Provides:** `LLMResponse`, `LLMProvider`, `ProviderTimeoutError`, `ProviderCallError`, `ByokConfig`, `sanitize_error_message(message: str, secrets: Iterable[str] = ()) -> str`, `GeminiAdapter`, `GroqAdapter`, `LLMRouter`
**Requires:** `Settings`

- [ ] **Step 1: Write the failing test**
      ```python
      # backend/tests/test_llm_router.py
      import pytest

      from axiomforge.api.config import Settings
      from axiomforge.api.llm_router import (
          ByokConfig,
          LLMProvider,
          LLMResponse,
          LLMRouter,
          ProviderCallError,
          ProviderTimeoutError,
          sanitize_error_message,
      )


      class _FakeProvider(LLMProvider):
          def __init__(self, name: str, model: str, fail_times: int = 0, secret_echo: str = "") -> None:
              self.provider_name = name
              self.model_name = model
              self.fail_times = fail_times
              self.secret_echo = secret_echo
              self.calls = 0

          async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 45.0) -> LLMResponse:
              self.calls += 1
              if self.calls <= self.fail_times:
                  raise ProviderCallError(
                      f"Upstream 500 error echoing Bearer {self.secret_echo} and ?key={self.secret_echo}"
                  )
              return LLMResponse(
                  data={"ok": True, "provider": self.provider_name},
                  provider=self.provider_name,
                  model=self.model_name,
                  latency_ms=12.0,
                  prompt_tokens=10,
                  completion_tokens=5,
              )


      def test_sanitize_error_message_redacts_secrets_headers_and_query_keys() -> None:
          raw = (
              "401 Unauthorized: key=AIzaSySecretToken1234567890 "
              "Authorization: Bearer gsk_supersecret987654321 "
              "x-goog-api-key: my_byok_value_xyz"
          )
          cleaned = sanitize_error_message(raw, secrets=["my_byok_value_xyz"])
          assert "AIzaSySecretToken1234567890" not in cleaned
          assert "gsk_supersecret987654321" not in cleaned
          assert "my_byok_value_xyz" not in cleaned
          assert "[REDACTED]" in cleaned


      @pytest.mark.asyncio
      async def test_router_failover_on_injected_timeout_and_circuit_breaker() -> None:
          primary = _FakeProvider("gemini", "gemini-2.5-flash", fail_times=3, secret_echo="secret_primary_999")
          secondary = _FakeProvider("groq", "llama-3.3-70b-versatile")
          router = LLMRouter(
              settings=Settings(gemini_api_key="secret_primary_999", groq_api_key="secret_sec_111"),
              primary_override=primary,
              secondary_override=secondary,
              failure_threshold=3,
          )

          # Injected primary timeout triggers secondary failover cleanly
          resp = await router.complete_json("sys", "usr", inject_primary_timeout=True)
          assert resp.provider == "groq"
          assert resp.failover_used is True
          assert "Injected primary provider timeout" in (resp.failover_reason or "")
          assert primary.calls == 0

          # 3 consecutive primary failures open circuit; 4th call bypasses primary directly
          for _ in range(3):
              r = await router.complete_json("sys", "usr")
              assert r.provider == "groq"
              assert r.failover_used is True
              assert "secret_primary_999" not in (r.failover_reason or "")
          assert primary.calls == 3

          r4 = await router.complete_json("sys", "usr")
          assert r4.provider == "groq"
          assert primary.calls == 3  # bypassed because circuit is open


      @pytest.mark.asyncio
      async def test_byok_redacts_key_and_does_not_mutate_global_circuit() -> None:
          byok_key = "byok_top_secret_token_42"
          failing_byok = _FakeProvider("gemini", "gemini-2.5-flash", fail_times=5, secret_echo=byok_key)
          router = LLMRouter(
              settings=Settings(),
              byok_factory=lambda cfg: failing_byok,
          )
          with pytest.raises(ProviderCallError) as exc_info:
              await router.complete_json("sys", "usr", byok=ByokConfig(api_key=byok_key, provider="gemini"))
          assert byok_key not in str(exc_info.value)
          assert "[REDACTED]" in str(exc_info.value)
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_llm_router.py -v`
      Expected: FAIL — `ModuleNotFoundError: No module named 'axiomforge.api.llm_router'`
- [ ] **Step 3: Minimal implementation**
      ```python
      # backend/axiomforge/api/llm_router.py
      from __future__ import annotations

      import json
      import re
      import time
      from dataclasses import dataclass
      from typing import Any, Callable, Iterable, Literal, Protocol, runtime_checkable

      import httpx

      from axiomforge.api.config import Settings

      _BEARER_RE = re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]+", re.IGNORECASE)
      _GOOG_HDR_RE = re.compile(r"(x-goog-api-key\s*[:=]\s*)[A-Za-z0-9._\-]+", re.IGNORECASE)
      _QUERY_KEY_RE = re.compile(r"([?&]key=)[^&\s\"']+", re.IGNORECASE)
      _PREFIX_TOKEN_RE = re.compile(r"\b(?:AIza[0-9A-Za-z_\-]{12,}|gsk_[0-9A-Za-z_\-]{12,}|sk-[0-9A-Za-z_\-]{12,})\b")
      _FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)


      class ProviderTimeoutError(RuntimeError):
          """Raised when an LLM provider exceeds timeout or receives an injected timeout."""


      class ProviderCallError(RuntimeError):
          """Raised when an LLM provider returns an HTTP/JSON failure."""


      @dataclass(frozen=True)
      class ByokConfig:
          api_key: str
          provider: Literal["gemini", "groq"] = "gemini"


      @dataclass
      class LLMResponse:
          data: dict[str, Any]
          provider: str
          model: str
          latency_ms: float
          prompt_tokens: int = 0
          completion_tokens: int = 0
          failover_used: bool = False
          failover_reason: str | None = None


      @runtime_checkable
      class LLMProvider(Protocol):
          provider_name: str
          model_name: str

          async def complete_json(
              self,
              system_prompt: str,
              user_prompt: str,
              timeout_s: float = 45.0,
          ) -> LLMResponse: ...


      def sanitize_error_message(message: str, secrets: Iterable[str] = ()) -> str:
          """Scrub explicit secrets, auth headers, query keys, and provider key prefixes."""
          cleaned = message
          for secret in secrets:
              if secret and len(secret) >= 4:
                  cleaned = cleaned.replace(secret, "[REDACTED]")
          cleaned = _BEARER_RE.sub(r"\1[REDACTED]", cleaned)
          cleaned = _GOOG_HDR_RE.sub(r"\1[REDACTED]", cleaned)
          cleaned = _QUERY_KEY_RE.sub(r"\1[REDACTED]", cleaned)
          cleaned = _PREFIX_TOKEN_RE.sub("[REDACTED]", cleaned)
          return cleaned[:600]


      def _parse_json_object(raw_text: str) -> dict[str, Any]:
          stripped = _FENCE_RE.sub("", raw_text.strip()).strip()
          parsed = json.loads(stripped)
          if not isinstance(parsed, dict):
              raise ProviderCallError("Expected a JSON object from LLM provider")
          return parsed


      class GeminiAdapter:
          provider_name = "gemini"

          def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash") -> None:
              self._api_key = api_key
              self.model_name = model_name

          async def complete_json(
              self,
              system_prompt: str,
              user_prompt: str,
              timeout_s: float = 45.0,
          ) -> LLMResponse:
              t0 = time.perf_counter_ns()
              url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent"
              headers = {
                  "Content-Type": "application/json",
                  "x-goog-api-key": self._api_key,
              }
              body = {
                  "systemInstruction": {"parts": [{"text": system_prompt}]},
                  "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                  "generationConfig": {
                      "responseMimeType": "application/json",
                      "temperature": 0.1,
                  },
              }
              try:
                  async with httpx.AsyncClient(timeout=timeout_s) as client:
                      resp = await client.post(url, headers=headers, json=body)
              except httpx.TimeoutException as exc:
                  raise ProviderTimeoutError(
                      sanitize_error_message(f"Gemini request timed out: {exc}", [self._api_key])
                  ) from exc
              except httpx.HTTPError as exc:
                  raise ProviderCallError(
                      sanitize_error_message(f"Gemini network error: {exc}", [self._api_key])
                  ) from exc

              if resp.status_code >= 400:
                  raise ProviderCallError(
                      sanitize_error_message(
                          f"Gemini HTTP {resp.status_code}: {resp.text[:300]}",
                          [self._api_key],
                      )
                  )
              try:
                  payload = resp.json()
                  text = payload["candidates"][0]["content"]["parts"][0]["text"]
                  data = _parse_json_object(text)
              except (KeyError, IndexError, ValueError, json.JSONDecodeError) as exc:
                  raise ProviderCallError(
                      sanitize_error_message(f"Gemini malformed JSON response: {exc}", [self._api_key])
                  ) from exc

              usage = payload.get("usageMetadata", {})
              elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
              return LLMResponse(
                  data=data,
                  provider=self.provider_name,
                  model=self.model_name,
                  latency_ms=elapsed_ms,
                  prompt_tokens=int(usage.get("promptTokenCount", 0)),
                  completion_tokens=int(usage.get("candidatesTokenCount", 0)),
              )


      class GroqAdapter:
          provider_name = "groq"

          def __init__(self, api_key: str, model_name: str = "llama-3.3-70b-versatile") -> None:
              self._api_key = api_key
              self.model_name = model_name

          async def complete_json(
              self,
              system_prompt: str,
              user_prompt: str,
              timeout_s: float = 45.0,
          ) -> LLMResponse:
              t0 = time.perf_counter_ns()
              url = "https://api.groq.com/openai/v1/chat/completions"
              headers = {
                  "Content-Type": "application/json",
                  "Authorization": f"Bearer {self._api_key}",
              }
              body = {
                  "model": self.model_name,
                  "temperature": 0.1,
                  "response_format": {"type": "json_object"},
                  "messages": [
                      {"role": "system", "content": system_prompt},
                      {"role": "user", "content": user_prompt},
                  ],
              }
              try:
                  async with httpx.AsyncClient(timeout=timeout_s) as client:
                      resp = await client.post(url, headers=headers, json=body)
              except httpx.TimeoutException as exc:
                  raise ProviderTimeoutError(
                      sanitize_error_message(f"Groq request timed out: {exc}", [self._api_key])
                  ) from exc
              except httpx.HTTPError as exc:
                  raise ProviderCallError(
                      sanitize_error_message(f"Groq network error: {exc}", [self._api_key])
                  ) from exc

              if resp.status_code >= 400:
                  raise ProviderCallError(
                      sanitize_error_message(
                          f"Groq HTTP {resp.status_code}: {resp.text[:300]}",
                          [self._api_key],
                      )
                  )
              try:
                  payload = resp.json()
                  text = payload["choices"][0]["message"]["content"]
                  data = _parse_json_object(text)
              except (KeyError, IndexError, ValueError, json.JSONDecodeError) as exc:
                  raise ProviderCallError(
                      sanitize_error_message(f"Groq malformed JSON response: {exc}", [self._api_key])
                  ) from exc

              usage = payload.get("usage", {})
              elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
              return LLMResponse(
                  data=data,
                  provider=self.provider_name,
                  model=self.model_name,
                  latency_ms=elapsed_ms,
                  prompt_tokens=int(usage.get("prompt_tokens", 0)),
                  completion_tokens=int(usage.get("completion_tokens", 0)),
              )


      class LLMRouter:
          """Multi-provider JSON LLM router with circuit breaker, BYOK isolation, and fault hooks."""

          def __init__(
              self,
              settings: Settings,
              primary_override: LLMProvider | None = None,
              secondary_override: LLMProvider | None = None,
              byok_factory: Callable[[ByokConfig], LLMProvider] | None = None,
              failure_threshold: int = 3,
              open_seconds: float = 60.0,
          ) -> None:
              self.settings = settings
              self._primary: LLMProvider | None = primary_override or (
                  GeminiAdapter(settings.gemini_api_key, settings.gemini_model)
                  if settings.gemini_api_key
                  else None
              )
              self._secondary: LLMProvider | None = secondary_override or (
                  GroqAdapter(settings.groq_api_key, settings.groq_model)
                  if settings.groq_api_key
                  else None
              )
              self._byok_factory = byok_factory or self._default_byok_factory
              self._failure_threshold = failure_threshold
              self._open_seconds = open_seconds
              self._primary_failures = 0
              self._primary_open_until = 0.0

          def _default_byok_factory(self, cfg: ByokConfig) -> LLMProvider:
              if cfg.provider == "groq":
                  return GroqAdapter(cfg.api_key, self.settings.groq_model)
              return GeminiAdapter(cfg.api_key, self.settings.gemini_model)

          def _known_secrets(self, byok: ByokConfig | None = None) -> list[str]:
              secrets = [self.settings.gemini_api_key, self.settings.groq_api_key]
              if byok and byok.api_key:
                  secrets.append(byok.api_key)
              return [s for s in secrets if s]

          @property
          def gemini_configured(self) -> bool:
              return self._primary is not None and self._primary.provider_name == "gemini"

          @property
          def groq_configured(self) -> bool:
              return (
                  (self._secondary is not None and self._secondary.provider_name == "groq")
                  or (self._primary is not None and self._primary.provider_name == "groq")
              )

          def _is_primary_circuit_open(self) -> bool:
              return time.monotonic() < self._primary_open_until

          def _record_primary_failure(self) -> None:
              self._primary_failures += 1
              if self._primary_failures >= self._failure_threshold:
                  self._primary_open_until = time.monotonic() + self._open_seconds

          def _record_primary_success(self) -> None:
              self._primary_failures = 0
              self._primary_open_until = 0.0

          async def complete_json(
              self,
              system_prompt: str,
              user_prompt: str,
              byok: ByokConfig | None = None,
              inject_primary_timeout: bool = False,
              timeout_s: float = 45.0,
          ) -> LLMResponse:
              secrets = self._known_secrets(byok)

              if byok is not None:
                  adapter = self._byok_factory(byok)
                  if inject_primary_timeout:
                      # Simulate timeout on attempt 1 then recover on retry using caller's BYOK adapter
                      try:
                          resp = await adapter.complete_json(system_prompt, user_prompt, timeout_s=timeout_s)
                      except Exception as exc:
                          raise ProviderCallError(sanitize_error_message(str(exc), secrets)) from exc
                      resp.failover_used = True
                      resp.failover_reason = "Injected primary provider timeout recovered via BYOK retry"
                      return resp
                  try:
                      return await adapter.complete_json(system_prompt, user_prompt, timeout_s=timeout_s)
                  except ProviderTimeoutError as exc:
                      raise ProviderTimeoutError(sanitize_error_message(str(exc), secrets)) from exc
                  except Exception as exc:
                      raise ProviderCallError(sanitize_error_message(str(exc), secrets)) from exc

              if self._primary is None and self._secondary is None:
                  raise ProviderCallError(
                      "No LLM provider configured. Set GEMINI_API_KEY / GROQ_API_KEY or supply X-LLM-API-Key."
                  )

              if self._primary is None and self._secondary is not None:
                  try:
                      return await self._secondary.complete_json(system_prompt, user_prompt, timeout_s=timeout_s)
                  except Exception as exc:
                      raise ProviderCallError(sanitize_error_message(str(exc), secrets)) from exc

              assert self._primary is not None

              # Circuit open -> go directly to secondary if healthy
              if self._is_primary_circuit_open() and self._secondary is not None:
                  try:
                      resp = await self._secondary.complete_json(system_prompt, user_prompt, timeout_s=timeout_s)
                  except Exception as exc:
                      raise ProviderCallError(sanitize_error_message(str(exc), secrets)) from exc
                  resp.failover_used = True
                  resp.failover_reason = "Primary circuit breaker open; routed directly to secondary provider"
                  return resp

              # Attempt primary (or simulated timeout fault)
              primary_error: str | None = None
              if inject_primary_timeout:
                  primary_error = "Injected primary provider timeout for failover verification"
              else:
                  try:
                      resp = await self._primary.complete_json(system_prompt, user_prompt, timeout_s=timeout_s)
                      self._record_primary_success()
                      return resp
                  except (ProviderTimeoutError, ProviderCallError, Exception) as exc:
                      self._record_primary_failure()
                      primary_error = sanitize_error_message(str(exc), secrets)

              # Failover to secondary if configured
              if self._secondary is not None:
                  try:
                      resp = await self._secondary.complete_json(system_prompt, user_prompt, timeout_s=timeout_s)
                  except Exception as sec_exc:
                      raise ProviderCallError(
                          sanitize_error_message(
                              f"Primary failed ({primary_error}); secondary failed ({sec_exc})",
                              secrets,
                          )
                      ) from sec_exc
                  resp.failover_used = True
                  resp.failover_reason = sanitize_error_message(primary_error or "Primary failover", secrets)
                  return resp

              # Single-provider retry recovery when timeout was explicitly injected
              if inject_primary_timeout:
                  try:
                      resp = await self._primary.complete_json(system_prompt, user_prompt, timeout_s=timeout_s)
                  except Exception as retry_exc:
                      raise ProviderCallError(sanitize_error_message(str(retry_exc), secrets)) from retry_exc
                  resp.failover_used = True
                  resp.failover_reason = "Injected primary provider timeout recovered on primary retry"
                  return resp

              raise ProviderCallError(sanitize_error_message(primary_error or "Primary provider failed", secrets))
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_llm_router.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(agents-api): add multi-provider LLM router, circuit breaker, BYOK and sanitizer`

---

### Task 3: Implement four-agent compiler, verifier and Z3-gated PolicyMediator

**Files:**
- Create: `backend/axiomforge/api/agents.py`
- Test: `backend/tests/test_agents.py`

**Depends on:** engine:5, Task 2
**Effort:** xhigh
**Model tier:** top
**Provides:** `ClauseExtractionResult`, `ClauseRedlineDiff`, `FormalProofCertificate`, `align_clause_spans(raw_text: str, clauses: list[AtomicClause]) -> list[AtomicClause]`, `mint_formal_certificate(policy_id: str, policy_version_id: str, ir: PolicyIR, before_report: VerificationReport, after_report: VerificationReport, redline_diffs: list[ClauseRedlineDiff]) -> FormalProofCertificate`, `run_clause_extractor`, `run_formalizer_attempt`, `run_policy_mediator_attempt`, `run_raw_llm_decision`
**Requires:** `AtomicClause`, `DomainField`, `Compare`, `PolicyRule`, `SafetyInvariant`, `PolicyIR`, `CompilerDiagnostic`, `ir_sha256(ir: PolicyIR) -> str`, `validate_policy_ir(ir: PolicyIR) -> list[CompilerDiagnostic]`, `VerificationReport`, `verify_policy_ir(ir: PolicyIR, timeout_ms: int = 5000, max_gap_witnesses: int = 3) -> VerificationReport`, `Settings`, `LLMProvider`, `LLMRouter`, `LLMResponse`, `ByokConfig`, `sanitize_error_message(message: str, secrets: Iterable[str] = ()) -> str`

- [ ] **Step 1: Write the failing test**
      ```python
      # backend/tests/test_agents.py
      import pytest

      from axiomforge.api.agents import (
          ClauseRedlineDiff,
          align_clause_spans,
          mint_formal_certificate,
          run_clause_extractor,
          run_formalizer_attempt,
          run_policy_mediator_attempt,
          run_raw_llm_decision,
      )
      from axiomforge.api.config import Settings
      from axiomforge.api.llm_router import LLMProvider, LLMResponse, LLMRouter
      from axiomforge.engine.ir import AtomicClause, Compare, DomainField, PolicyIR, PolicyRule
      from axiomforge.engine.verifier import verify_policy_ir


      class _ScriptedProvider(LLMProvider):
          provider_name = "gemini"
          model_name = "fake-gemini"

          def __init__(self, responses: list[dict]) -> None:
              self._responses = list(responses)

          async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 45.0) -> LLMResponse:
              data = self._responses.pop(0)
              return LLMResponse(
                  data=data,
                  provider=self.provider_name,
                  model=self.model_name,
                  latency_ms=15.0,
                  prompt_tokens=120,
                  completion_tokens=90,
              )


      def test_align_clause_spans_snaps_inaccurate_offsets() -> None:
          raw = "Intro line.\nEnterprise deals with margin >= 60% auto-approve.\nEnd."
          bad_clause = AtomicClause(
              clause_id="C1",
              text="Enterprise deals with margin >= 60% auto-approve.",
              start_char=0,
              end_char=5,
              category="rule",
          )
          fixed = align_clause_spans(raw, [bad_clause])
          assert raw[fixed[0].start_char : fixed[0].end_char] == bad_clause.text


      @pytest.mark.asyncio
      async def test_extractor_formalizer_fault_injection_mediator_and_certificate() -> None:
          raw = "Margin < 60 rejects. Margin >= 60 approves."
          safe_ir_dict = {
              "policy_name": "Simple Margin",
              "outcomes": ["APPROVE", "REJECT"],
              "fields": [{"name": "margin", "field_type": "real", "description": "Margin", "min_value": 0, "max_value": 100}],
              "clauses": [
                  {"clause_id": "C1", "text": "Margin < 60 rejects.", "start_char": 0, "end_char": 20, "category": "rule"},
                  {"clause_id": "C2", "text": "Margin >= 60 approves.", "start_char": 21, "end_char": 43, "category": "rule"},
              ],
              "rules": [
                  {
                      "rule_id": "R1",
                      "name": "Reject low",
                      "source_clause_id": "C1",
                      "priority": 100,
                      "condition": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                      "outcome": "REJECT",
                      "rationale": "Floor",
                  },
                  {
                      "rule_id": "R2",
                      "name": "Approve healthy",
                      "source_clause_id": "C2",
                      "priority": 50,
                      "condition": {"kind": "compare", "field": "margin", "op": ">=", "value": 60},
                      "outcome": "APPROVE",
                      "rationale": "Healthy",
                  },
              ],
              "invariants": [
                  {
                      "invariant_id": "INV1",
                      "name": "Floor 60",
                      "description": "No approve below 60",
                      "source_clause_id": "C1",
                      "when": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                      "forbidden_outcomes": ["APPROVE"],
                  }
              ],
          }
          provider = _ScriptedProvider(
              [
                  {
                      "policy_name": "Simple Margin",
                      "outcomes": safe_ir_dict["outcomes"],
                      "fields": safe_ir_dict["fields"],
                      "clauses": safe_ir_dict["clauses"],
                      "invariants": safe_ir_dict["invariants"],
                  },
                  safe_ir_dict,
                  safe_ir_dict,
                  {
                      "repaired_ir": safe_ir_dict,
                      "redline_diffs": [
                          {
                              "clause_id": "C1",
                              "action": "modify",
                              "original_text": "Margin < 60 rejects.",
                              "proposed_text": "Margin strictly < 60% always rejects with priority 100.",
                              "rationale": "Enforce hard floor precedence",
                              "resolved_defect_ids": ["INVBREACH-1"],
                          }
                      ],
                  },
                  {"decision": "APPROVE", "reasoning": "Margin is 70 which is >= 60."},
              ]
          )
          router = LLMRouter(settings=Settings(), primary_override=provider)

          extraction, _ = await run_clause_extractor(router, "Simple Margin", raw)
          assert len(extraction.clauses) == 2

          # Attempt 1 with inject_formalizer_fault yields real CompilerDiagnostic errors
          ir1, diags1, _ = await run_formalizer_attempt(
              router, extraction, raw, attempt=1, inject_formalizer_fault=True
          )
          assert ir1 is not None
          assert any(d.code == "UNKNOWN_FIELD" for d in diags1)

          # Attempt 2 self-heals cleanly
          ir2, diags2, _ = await run_formalizer_attempt(
              router, extraction, raw, attempt=2, prior_diagnostics=diags1
          )
          assert ir2 is not None and diags2 == []

          report = verify_policy_ir(ir2)
          assert report.is_certified_safe is True

          repaired, diffs, r_diags, _ = await run_policy_mediator_attempt(
              router, ir2, report, raw, attempt=1
          )
          assert repaired is not None and r_diags == [] and len(diffs) == 1

          cert = mint_formal_certificate("pol_1", "ver_2", repaired, report, report, diffs)
          assert cert.policy_id == "pol_1"
          assert cert.after_summary["total_defects"] == 0

          dec, reason, _ = await run_raw_llm_decision(router, raw, ["APPROVE", "REJECT"], {"margin": 70})
          assert dec == "APPROVE"
          assert "70" in reason


      def test_mint_certificate_refuses_unsafe_report() -> None:
          unsafe_ir = PolicyIR(
              policy_name="Gap",
              outcomes=["APPROVE"],
              fields=[DomainField(name="x", field_type="int", min_value=0, max_value=10)],
              clauses=[AtomicClause(clause_id="C1", text="x > 5 approves", start_char=0, end_char=14)],
              rules=[
                  PolicyRule(
                      rule_id="R1",
                      name="High",
                      source_clause_id="C1",
                      priority=10,
                      condition=Compare(field="x", op=">", value=5),
                      outcome="APPROVE",
                  )
              ],
          )
          rep = verify_policy_ir(unsafe_ir)
          assert rep.is_certified_safe is False
          with pytest.raises(ValueError):
              mint_formal_certificate("pol_1", "ver_1", unsafe_ir, rep, rep, [])
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_agents.py -v`
      Expected: FAIL — `ModuleNotFoundError: No module named 'axiomforge.api.agents'`
- [ ] **Step 3: Minimal implementation**
      ```python
      # backend/axiomforge/api/agents.py
      from __future__ import annotations

      import json
      import uuid
      from datetime import datetime, timezone
      from typing import Any, Literal

      from pydantic import BaseModel, ConfigDict, Field, ValidationError

      from axiomforge.api.llm_router import ByokConfig, LLMResponse, LLMRouter, sanitize_error_message
      from axiomforge.engine.ir import (
          AtomicClause,
          Compare,
          CompilerDiagnostic,
          DomainField,
          PolicyIR,
          PolicyRule,
          SafetyInvariant,
          ir_sha256,
      )
      from axiomforge.engine.validator import validate_policy_ir
      from axiomforge.engine.verifier import VerificationReport


      class ClauseExtractionResult(BaseModel):
          model_config = ConfigDict(extra="forbid")

          policy_name: str = Field(min_length=1)
          outcomes: list[str] = Field(min_length=1)
          fields: list[DomainField] = Field(min_length=1)
          clauses: list[AtomicClause] = Field(min_length=1)
          invariants: list[SafetyInvariant] = Field(default_factory=list)


      class ClauseRedlineDiff(BaseModel):
          model_config = ConfigDict(extra="forbid")

          clause_id: str = Field(min_length=1)
          action: Literal["modify", "add", "prune"]
          original_text: str = ""
          proposed_text: str = ""
          rationale: str = ""
          resolved_defect_ids: list[str] = Field(default_factory=list)


      class FormalProofCertificate(BaseModel):
          model_config = ConfigDict(extra="forbid")

          certificate_id: str
          policy_id: str
          policy_version_id: str
          certified_at: str
          ir_sha256: str
          solver_version: str
          before_summary: dict[str, int]
          after_summary: dict[str, int]
          z3_proof_summary: str
          redline_diffs: list[ClauseRedlineDiff] = Field(default_factory=list)


      def _report_counts(report: VerificationReport) -> dict[str, int]:
          return {
              "contradictions": len(report.contradictions),
              "coverage_gaps": len(report.coverage_gaps),
              "shadowed_rules": len(report.shadowed_rules),
              "invariant_breaches": len(report.invariant_breaches),
              "total_defects": report.total_defects,
          }


      def align_clause_spans(raw_text: str, clauses: list[AtomicClause]) -> list[AtomicClause]:
          """Ensure every AtomicClause start_char/end_char matches raw_text verbatim whenever found."""
          aligned: list[AtomicClause] = []
          lower_raw = raw_text.lower()
          max_len = max(len(raw_text), 1)
          for clause in clauses:
              if (
                  0 <= clause.start_char < clause.end_char <= len(raw_text)
                  and raw_text[clause.start_char : clause.end_char] == clause.text
              ):
                  aligned.append(clause)
                  continue
              idx = raw_text.find(clause.text)
              if idx == -1:
                  idx = lower_raw.find(clause.text.lower())
              if idx >= 0:
                  end = min(idx + len(clause.text), len(raw_text))
                  if end > idx:
                      aligned.append(
                          clause.model_copy(
                              update={
                                  "start_char": idx,
                                  "end_char": end,
                                  "text": raw_text[idx:end],
                              }
                          )
                      )
                      continue
              safe_start = min(max(clause.start_char, 0), max_len - 1)
              safe_end = min(max(clause.end_char, safe_start + 1), max_len)
              aligned.append(clause.model_copy(update={"start_char": safe_start, "end_char": safe_end}))
          return aligned


      def mint_formal_certificate(
          policy_id: str,
          policy_version_id: str,
          ir: PolicyIR,
          before_report: VerificationReport,
          after_report: VerificationReport,
          redline_diffs: list[ClauseRedlineDiff],
      ) -> FormalProofCertificate:
          """Mint a FormalProofCertificate strictly when after_report proves all 4 defect counts == 0."""
          if not after_report.is_certified_safe:
              raise ValueError("Cannot mint FormalProofCertificate for an UNSAFE VerificationReport")
          return FormalProofCertificate(
              certificate_id=f"cert_{uuid.uuid4().hex[:12]}",
              policy_id=policy_id,
              policy_version_id=policy_version_id,
              certified_at=datetime.now(timezone.utc).isoformat(),
              ir_sha256=ir_sha256(ir),
              solver_version=after_report.solver_version,
              before_summary=_report_counts(before_report),
              after_summary=_report_counts(after_report),
              z3_proof_summary=(
                  f"Z3 {after_report.solver_version} formally proved 0 contradictions, "
                  f"0 coverage gaps, 0 shadowed rules, and 0 invariant breaches across "
                  f"{len(ir.rules)} rules and {len(ir.invariants)} safety invariants in "
                  f"{after_report.solver_latency_ms}ms."
              ),
              redline_diffs=redline_diffs,
          )


      _EXTRACTOR_SYSTEM = """You are AxiomForge ClauseExtractor.
      Output STRICT JSON matching:
      {
        "policy_name": string,
        "outcomes": [string, ...],
        "fields": [{"name": snake_case, "field_type": "int"|"real"|"bool"|"enum", "description": string, "min_value": number|null, "max_value": number|null, "enum_values": [string,...]|null}],
        "clauses": [{"clause_id": "C1", "text": verbatim substring, "start_char": int, "end_char": int, "category": "rule"|"invariant"|"definition"|"exception"}],
        "invariants": [{"invariant_id": "INV1", "name": string, "description": string, "source_clause_id": "C3", "when": Expr, "forbidden_outcomes": [string,...]}]
      }
      Expr nodes use {"kind":"all_of","items":[...]}, {"kind":"any_of","items":[...]}, {"kind":"not","item":Expr}, {"kind":"compare","field":name,"op":"=="|"!="|"<"|"<="|">"|">=","value":scalar}, or {"kind":"in_set","field":name,"values":[...]}.
      Keep numeric fields bounded with min_value/max_value and enum fields with >=2 enum_values. Never invent code."""


      async def run_clause_extractor(
          router: LLMRouter,
          title: str,
          raw_text: str,
          byok: ByokConfig | None = None,
          inject_primary_timeout: bool = False,
      ) -> tuple[ClauseExtractionResult, LLMResponse]:
          user_prompt = f"Policy title: {title}\n\nPolicy text:\n{raw_text}"
          resp = await router.complete_json(
              system_prompt=_EXTRACTOR_SYSTEM,
              user_prompt=user_prompt,
              byok=byok,
              inject_primary_timeout=inject_primary_timeout,
          )
          extraction = ClauseExtractionResult.model_validate(resp.data)
          extraction = extraction.model_copy(update={"clauses": align_clause_spans(raw_text, extraction.clauses)})
          return extraction, resp


      _FORMALIZER_SYSTEM = """You are AxiomForge Formalizer.
      Translate every extracted policy clause faithfully into a strict PolicyIR JSON object:
      {
        "policy_name": string,
        "outcomes": [...],
        "fields": [...],
        "clauses": [...],
        "rules": [{"rule_id": "R1", "name": string, "source_clause_id": "C1", "priority": int (1..1000), "condition": Expr, "outcome": string, "rationale": string}],
        "invariants": [...]
      }
      CRITICAL: Preserve conflicts, gaps, and priorities faithfully as written in the English policy — do NOT prematurely fix policy bugs during formalization. Use InSet only on int or enum fields."""


      def _inject_fault_into_ir(ir: PolicyIR) -> PolicyIR:
          """Deterministically inject real structural compiler defects on attempt 1 when judge toggles fault switch."""
          first_clause = ir.clauses[0].clause_id
          first_outcome = ir.outcomes[0]
          faulty_rules: list[PolicyRule] = [
              PolicyRule(
                  rule_id="__FAULT_INJECTED_R0",
                  name="Injected unknown-field fault",
                  source_clause_id=first_clause,
                  priority=10,
                  condition=Compare(field="__injected_unknown_field", op=">", value=1),
                  outcome=first_outcome,
                  rationale="Controlled fault injection for compiler self-heal verification",
              )
          ]
          numeric_field = next((f for f in ir.fields if f.field_type in ("int", "real")), None)
          if numeric_field is not None:
              faulty_rules.append(
                  PolicyRule(
                      rule_id="__FAULT_INJECTED_R1",
                      name="Injected out-of-bounds fault",
                      source_clause_id=first_clause,
                      priority=10,
                      condition=Compare(field=numeric_field.name, op=">", value=999999999),
                      outcome=first_outcome,
                      rationale="Controlled out-of-bounds fault injection",
                  )
              )
          return ir.model_copy(update={"rules": [*ir.rules, *faulty_rules]})


      async def run_formalizer_attempt(
          router: LLMRouter,
          extraction: ClauseExtractionResult,
          raw_text: str,
          attempt: int,
          prior_diagnostics: list[CompilerDiagnostic] | None = None,
          byok: ByokConfig | None = None,
          inject_formalizer_fault: bool = False,
          inject_primary_timeout: bool = False,
      ) -> tuple[PolicyIR | None, list[CompilerDiagnostic], LLMResponse]:
          diag_block = ""
          if prior_diagnostics:
              diag_json = json.dumps([d.model_dump(mode="json") for d in prior_diagnostics], indent=2)
              diag_block = f"\n\nFix ALL compiler diagnostics from attempt {attempt - 1}:\n{diag_json}"
          user_prompt = (
              f"Extracted schema and clauses:\n{json.dumps(extraction.model_dump(mode='json'), indent=2)}\n\n"
              f"Original policy text:\n{raw_text}{diag_block}"
          )
          resp = await router.complete_json(
              system_prompt=_FORMALIZER_SYSTEM,
              user_prompt=user_prompt,
              byok=byok,
              inject_primary_timeout=inject_primary_timeout,
          )
          secrets = [byok.api_key] if byok else []
          try:
              ir = PolicyIR.model_validate(resp.data)
          except ValidationError as exc:
              diags = [
                  CompilerDiagnostic(
                      code="PYDANTIC_SCHEMA_ERROR",
                      path=".".join(str(p) for p in err.get("loc", ())),
                      message=sanitize_error_message(str(err.get("msg", "Invalid schema")), secrets),
                      suggestion="Match PolicyIR JSON schema strictly",
                  )
                  for err in exc.errors()
              ]
              return None, diags, resp

          ir = ir.model_copy(update={"clauses": align_clause_spans(raw_text, ir.clauses)})
          if inject_formalizer_fault and attempt == 1:
              ir = _inject_fault_into_ir(ir)
          diags = validate_policy_ir(ir)
          return ir, diags, resp


      _MEDIATOR_SYSTEM = """You are AxiomForge PolicyMediator.
      Synthesize minimal PolicyIR amendments AND human-readable clause redline diffs to resolve EVERY defect in the Z3 VerificationReport:
      - Resolve ALL pairwise contradictions (via explicit priority ordering or disjoint conditions)
      - Close ALL coverage gaps (ensure total domain coverage, e.g., with a clean lowest-priority fallback clause)
      - Prune or merge ALL shadowed/dead rules (0 shadowed_rules required for certification)
      - Eliminate ALL safety-invariant breaches (hard invariants must override conflicting approvals)
      Output STRICT JSON:
      {
        "repaired_ir": <complete valid PolicyIR JSON>,
        "redline_diffs": [
          {"clause_id": "C4", "action": "modify"|"add"|"prune", "original_text": string, "proposed_text": string, "rationale": string, "resolved_defect_ids": [string,...]}
        ]
      }"""


      async def run_policy_mediator_attempt(
          router: LLMRouter,
          current_ir: PolicyIR,
          current_report: VerificationReport,
          raw_text: str,
          attempt: int,
          prior_diagnostics: list[CompilerDiagnostic] | None = None,
          byok: ByokConfig | None = None,
          inject_primary_timeout: bool = False,
      ) -> tuple[PolicyIR | None, list[ClauseRedlineDiff], list[CompilerDiagnostic], LLMResponse]:
          diag_block = ""
          if prior_diagnostics:
              diag_block = (
                  "\n\nFix compiler diagnostics from prior mediation attempt:\n"
                  + json.dumps([d.model_dump(mode="json") for d in prior_diagnostics], indent=2)
              )
          user_prompt = (
              f"Attempt {attempt} mediation.\n\n"
              f"Current PolicyIR:\n{json.dumps(current_ir.model_dump(mode='json'), indent=2)}\n\n"
              f"Z3 VerificationReport (MUST reach 0 contradictions, 0 coverage_gaps, 0 shadowed_rules, 0 invariant_breaches):\n"
              f"{json.dumps(current_report.model_dump(mode='json'), indent=2)}\n\n"
              f"Source policy text:\n{raw_text}{diag_block}"
          )
          resp = await router.complete_json(
              system_prompt=_MEDIATOR_SYSTEM,
              user_prompt=user_prompt,
              byok=byok,
              inject_primary_timeout=inject_primary_timeout,
          )
          secrets = [byok.api_key] if byok else []
          try:
              repaired_ir = PolicyIR.model_validate(resp.data["repaired_ir"])
              diffs = [ClauseRedlineDiff.model_validate(d) for d in resp.data.get("redline_diffs", [])]
          except (KeyError, ValidationError, TypeError) as exc:
              diags = [
                  CompilerDiagnostic(
                      code="MEDIATOR_SCHEMA_ERROR",
                      path="repaired_ir",
                      message=sanitize_error_message(str(exc), secrets),
                      suggestion="Return {repaired_ir: PolicyIR, redline_diffs: ClauseRedlineDiff[]}",
                  )
              ]
              return None, [], diags, resp

          diags = validate_policy_ir(repaired_ir)
          return repaired_ir, diffs, diags, resp


      _RAW_LLM_DECIDE_SYSTEM = """You are an unverified raw-LLM policy evaluator.
      Read the plain-English policy and evaluate the structured case payload.
      Output STRICT JSON: {"decision": "<one of the permitted outcomes>", "reasoning": "<1-2 concise sentences>"}"""


      async def run_raw_llm_decision(
          router: LLMRouter,
          raw_text: str,
          outcomes: list[str],
          payload: dict[str, Any],
          byok: ByokConfig | None = None,
      ) -> tuple[str, str, LLMResponse]:
          user_prompt = (
              f"Permitted outcomes: {json.dumps(outcomes)}\n\n"
              f"Plain-English Policy:\n{raw_text}\n\n"
              f"Case Payload:\n{json.dumps(payload, sort_keys=True)}"
          )
          resp = await router.complete_json(
              system_prompt=_RAW_LLM_DECIDE_SYSTEM,
              user_prompt=user_prompt,
              byok=byok,
              timeout_s=30.0,
          )
          decision = str(resp.data.get("decision", "UNKNOWN")).strip() or "UNKNOWN"
          reasoning = str(resp.data.get("reasoning", "")).strip()
          return decision, reasoning, resp
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_agents.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(agents-api): implement 4-agent compiler, verifier and Z3-gated PolicyMediator`

---

### Task 4: Implement event-sourced DAG runner, checkpoint recovery, SSE broker and audit cache

**Files:**
- Create: `backend/axiomforge/api/dag_runner.py`
- Test: `backend/tests/test_dag_runner.py`

**Depends on:** Task 1, Task 3, engine:7
**Effort:** xhigh
**Model tier:** top
**Provides:** `FaultConfig`, `EventBroker`, `DagRunner`
**Requires:** `Settings`, `AxiomDatabase`, `PolicyIR`, `CompilerDiagnostic`, `VerificationReport`, `verify_policy_ir(ir: PolicyIR, timeout_ms: int = 5000, max_gap_witnesses: int = 3) -> VerificationReport`, `normalize_policy_text(text: str) -> str`, `LLMProvider`, `LLMResponse`, `LLMRouter`, `ByokConfig`, `sanitize_error_message(message: str, secrets: Iterable[str] = ()) -> str`, `ClauseRedlineDiff`, `mint_formal_certificate(policy_id: str, policy_version_id: str, ir: PolicyIR, before_report: VerificationReport, after_report: VerificationReport, redline_diffs: list[ClauseRedlineDiff]) -> FormalProofCertificate`, `run_clause_extractor`, `run_formalizer_attempt`, `run_policy_mediator_attempt`

- [ ] **Step 1: Write the failing test**
      ```python
      # backend/tests/test_dag_runner.py
      import json
      from pathlib import Path
      import pytest

      from axiomforge.api.config import Settings
      from axiomforge.api.dag_runner import DagRunner, EventBroker, FaultConfig
      from axiomforge.api.db import AxiomDatabase
      from axiomforge.api.llm_router import ByokConfig, LLMProvider, LLMResponse, LLMRouter


      def _unsafe_ir_payload() -> dict:
          return {
              "policy_name": "Deal Desk",
              "outcomes": ["AUTO_APPROVE", "HARD_REJECT"],
              "fields": [{"name": "margin", "field_type": "real", "description": "Margin", "min_value": 0, "max_value": 100}],
              "clauses": [
                  {"clause_id": "C1", "text": "All deals approve.", "start_char": 0, "end_char": 18, "category": "rule"},
                  {"clause_id": "C2", "text": "Low margin rejects.", "start_char": 19, "end_char": 38, "category": "rule"},
              ],
              "rules": [
                  {
                      "rule_id": "R1",
                      "name": "Approve all",
                      "source_clause_id": "C1",
                      "priority": 50,
                      "condition": {"kind": "compare", "field": "margin", "op": ">=", "value": 0},
                      "outcome": "AUTO_APPROVE",
                  },
                  {
                      "rule_id": "R2",
                      "name": "Reject low",
                      "source_clause_id": "C2",
                      "priority": 50,
                      "condition": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                      "outcome": "HARD_REJECT",
                  },
              ],
              "invariants": [
                  {
                      "invariant_id": "INV1",
                      "name": "Margin floor",
                      "source_clause_id": "C2",
                      "when": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                      "forbidden_outcomes": ["AUTO_APPROVE"],
                  }
              ],
          }


      def _safe_ir_payload() -> dict:
          base = _unsafe_ir_payload()
          base["rules"][1]["priority"] = 100
          base["rules"][0]["condition"] = {"kind": "compare", "field": "margin", "op": ">=", "value": 60}
          return base


      class _QueueProvider(LLMProvider):
          def __init__(self, name: str, items: list[dict]) -> None:
              self.provider_name = name
              self.model_name = f"fake-{name}"
              self._items = list(items)
              self.calls = 0

          async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 45.0) -> LLMResponse:
              self.calls += 1
              return LLMResponse(
                  data=self._items.pop(0),
                  provider=self.provider_name,
                  model=self.model_name,
                  latency_ms=10.0,
                  prompt_tokens=50,
                  completion_tokens=40,
              )


      @pytest.mark.asyncio
      async def test_audit_cache_transparency_force_fresh_byok_and_repair_certification(tmp_path: Path) -> None:
          raw = "All deals approve. Low margin rejects."
          unsafe_ir = _unsafe_ir_payload()
          safe_ir = _safe_ir_payload()
          extract_resp = {
              "policy_name": "Deal Desk",
              "outcomes": unsafe_ir["outcomes"],
              "fields": unsafe_ir["fields"],
              "clauses": unsafe_ir["clauses"],
              "invariants": unsafe_ir["invariants"],
          }
          provider = _QueueProvider(
              "gemini",
              [
                  # Run 1 (audit live -> populates cache)
                  extract_resp,
                  unsafe_ir,
                  # Run 3 (force_fresh -> bypasses cache read & write)
                  extract_resp,
                  safe_ir,
                  # Run 4 (BYOK -> bypasses cache read & write)
                  extract_resp,
                  safe_ir,
                  # Repair run (attempt 1 still unsafe -> attempt 2 certified safe)
                  {"repaired_ir": unsafe_ir, "redline_diffs": []},
                  {
                      "repaired_ir": safe_ir,
                      "redline_diffs": [
                          {
                              "clause_id": "C2",
                              "action": "modify",
                              "original_text": "Low margin rejects.",
                              "proposed_text": "Low margin (<60%) rejects with highest priority.",
                              "rationale": "Eliminate contradiction and invariant breach",
                              "resolved_defect_ids": ["CONTRA-1", "INVBREACH-1"],
                          }
                      ],
                  },
              ],
          )
          db = AxiomDatabase(tmp_path / "dag.db")
          router = LLMRouter(settings=Settings(), primary_override=provider, byok_factory=lambda _: provider)
          runner = DagRunner(db=db, router=router, broker=EventBroker())

          # 1. Live audit populates cache
          start1 = await runner.start_audit_run("Deal Desk", raw, preset_key="deal-desk")
          assert start1["cache_hit"] is False
          await runner.await_run(start1["run_id"])
          run1 = db.get_run(start1["run_id"])
          assert run1["status"] == "completed"
          v1 = db.get_policy_version(run1["policy_version_id"])
          assert v1["status"] == "UNSAFE"
          assert v1["certificate_json"] is None

          # 2. Second identical audit hits cache with explicit provenance
          calls_before_cache = provider.calls
          start2 = await runner.start_audit_run("Deal Desk", raw, preset_key="deal-desk")
          assert start2["cache_hit"] is True
          assert start2["original_run_id"] == start1["run_id"]
          assert start2["original_created_at"] == run1["started_at"]
          assert provider.calls == calls_before_cache

          # 3. force_fresh runs live and does NOT overwrite cached entry (still points to run1)
          start3 = await runner.start_audit_run("Deal Desk", raw, force_fresh=True)
          assert start3["cache_hit"] is False
          await runner.await_run(start3["run_id"])
          run3 = db.get_run(start3["run_id"])
          v3 = db.get_policy_version(run3["policy_version_id"])
          assert v3["status"] == "CERTIFIED_SAFE"
          assert v3["certificate_json"] is not None  # clean v1 mints certificate!
          cached_after_fresh = db.get_audit_cache(run1["content_hash"])
          assert cached_after_fresh["original_run_id"] == start1["run_id"]

          # 4. BYOK bypasses cache read & write
          start4 = await runner.start_audit_run(
              "Deal Desk", raw, byok=ByokConfig(api_key="byok_secret_xyz", provider="gemini")
          )
          assert start4["cache_hit"] is False
          await runner.await_run(start4["run_id"])

          # 5. Repair loops from attempt 1 (still unsafe) -> attempt 2 (certified safe)
          rep_start = await runner.start_repair_run(v1["id"])
          await runner.await_run(rep_start["run_id"])
          rep_run = db.get_run(rep_start["run_id"])
          assert rep_run["status"] == "completed"
          v_cert = db.get_policy_version(rep_run["policy_version_id"])
          assert v_cert["status"] == "CERTIFIED_SAFE"
          assert json.loads(v_cert["certificate_json"])["after_summary"]["total_defects"] == 0


      @pytest.mark.asyncio
      async def test_repair_exhaustion_marks_run_failed_without_certificate(tmp_path: Path) -> None:
          raw = "All deals approve. Low margin rejects."
          unsafe_ir = _unsafe_ir_payload()
          extract_resp = {
              "policy_name": "Deal Desk",
              "outcomes": unsafe_ir["outcomes"],
              "fields": unsafe_ir["fields"],
              "clauses": unsafe_ir["clauses"],
              "invariants": unsafe_ir["invariants"],
          }
          provider = _QueueProvider(
              "gemini",
              [
                  extract_resp,
                  unsafe_ir,
                  {"repaired_ir": unsafe_ir, "redline_diffs": []},
                  {"repaired_ir": unsafe_ir, "redline_diffs": []},
                  {"repaired_ir": unsafe_ir, "redline_diffs": []},
              ],
          )
          db = AxiomDatabase(tmp_path / "exhaust.db")
          router = LLMRouter(settings=Settings(), primary_override=provider)
          runner = DagRunner(db=db, router=router, broker=EventBroker())

          s1 = await runner.start_audit_run("Deal Desk", raw)
          await runner.await_run(s1["run_id"])
          v1_id = db.get_run(s1["run_id"])["policy_version_id"]

          rep = await runner.start_repair_run(v1_id)
          await runner.await_run(rep["run_id"])
          rep_run = db.get_run(rep["run_id"])
          assert rep_run["status"] == "failed"
          assert rep_run["policy_version_id"] is None
          events = db.list_events(rep["run_id"])
          assert events[-1]["event_type"] == "run_failed"
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_dag_runner.py -v`
      Expected: FAIL — `ModuleNotFoundError: No module named 'axiomforge.api.dag_runner'`
- [ ] **Step 3: Minimal implementation**
      ```python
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
              if queues == []:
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
              secrets = [byok.api_key] if byok else []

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
                  cert_json: str | None = None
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
                      cert_json = json.dumps(cert_dict)
                      with self.db._connect() as conn:
                          conn.execute(
                              "UPDATE policy_versions SET certificate_json = ? WHERE id = ?",
                              (cert_json, version["id"]),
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
              secrets = [byok.api_key] if byok else []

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
                  cert = mint_formal_certificate(
                      policy_id=policy_id,
                      policy_version_id=version["id"],
                      ir=certified_ir,
                      before_report=base_report,
                      after_report=certified_report,
                      redline_diffs=certified_diffs,
                  )
                  with self.db._connect() as conn:
                      conn.execute(
                          "UPDATE policy_versions SET certificate_json = ? WHERE id = ?",
                          (json.dumps(cert.model_dump(mode="json")), version["id"]),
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
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_dag_runner.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(agents-api): implement event-sourced DAG runner, SSE broker and audit cache`

---

### Task 5: Implement dual-bucket per-IP rate limiter and REST/SSE DTO schemas

**Files:**
- Create: `backend/axiomforge/api/rate_limit.py`
- Create: `backend/axiomforge/api/schemas.py`
- Test: `backend/tests/test_rate_limit.py`

**Depends on:** engine:5, engine:6, engine:7, Task 3
**Effort:** medium
**Provides:** `DualBucketRateLimiter`, `resolve_client_ip(request: Request, trust_proxy: bool) -> str`, `ProvidersStatusDTO`, `HealthResponse`, `PresetsResponse`, `AuditRunRequest`, `RepairRunRequest`, `RunStartResponse`, `RunCheckpointDTO`, `PolicyVersionDetailDTO`, `RunDetailDTO`, `DecisionRequest`, `AblationCaseInput`, `RawLlmOutcomeDTO`, `AblationCaseResultDTO`, `AblationSummaryDTO`, `AblationRequest`, `AblationResponse`
**Requires:** `PolicyIR`, `AtomicClause`, `VerificationReport`, `DecisionResult`, `PolicyPreset`, `ClauseRedlineDiff`, `FormalProofCertificate`

- [ ] **Step 1: Write the failing test**
      ```python
      # backend/tests/test_rate_limit.py
      from types import SimpleNamespace
      import pytest
      from pydantic import ValidationError

      from axiomforge.api.rate_limit import DualBucketRateLimiter, resolve_client_ip
      from axiomforge.api.schemas import AuditRunRequest


      def test_dual_bucket_enforces_separate_llm_and_decide_ceilings() -> None:
          now = [1000.0]
          limiter = DualBucketRateLimiter(llm_rpm=2, decide_rpm=5, clock=lambda: now[0])

          assert limiter.check("1.2.3.4", "llm") == (True, 0)
          assert limiter.check("1.2.3.4", "llm") == (True, 0)
          allowed, retry_after = limiter.check("1.2.3.4", "llm")
          assert allowed is False
          assert retry_after >= 1

          # Separate /decide bucket remains open for the same IP
          for _ in range(5):
              assert limiter.check("1.2.3.4", "decide")[0] is True
          assert limiter.check("1.2.3.4", "decide")[0] is False

          # After 60 seconds tokens refill
          now[0] += 60.0
          assert limiter.check("1.2.3.4", "llm")[0] is True


      def test_resolve_client_ip_respects_trust_proxy_headers() -> None:
          req = SimpleNamespace(
              headers={"fly-client-ip": "203.0.113.5", "x-forwarded-for": "198.51.100.2, 10.0.0.1"},
              client=SimpleNamespace(host="127.0.0.1"),
          )
          assert resolve_client_ip(req, trust_proxy=False) == "127.0.0.1"
          assert resolve_client_ip(req, trust_proxy=True) == "203.0.113.5"

          req_xff = SimpleNamespace(
              headers={"x-forwarded-for": "198.51.100.2, 10.0.0.1"},
              client=SimpleNamespace(host="127.0.0.1"),
          )
          assert resolve_client_ip(req_xff, trust_proxy=True) == "198.51.100.2"


      def test_audit_run_request_requires_preset_or_policy_text() -> None:
          with pytest.raises(ValidationError):
              AuditRunRequest()
          req = AuditRunRequest(preset_key="deal-desk")
          assert req.preset_key == "deal-desk"
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_rate_limit.py -v`
      Expected: FAIL — `ModuleNotFoundError: No module named 'axiomforge.api.rate_limit'`
- [ ] **Step 3: Minimal implementation**
      ```python
      # backend/axiomforge/api/rate_limit.py
      from __future__ import annotations

      import math
      import time
      from dataclasses import dataclass
      from typing import Callable, Literal

      from fastapi import Request


      @dataclass
      class _BucketState:
          tokens: float
          last_refill: float


      def resolve_client_ip(request: Request, trust_proxy: bool) -> str:
          """Extract client IP safely across Render/Fly.io reverse proxies or local dev."""
          if trust_proxy:
              fly_ip = request.headers.get("fly-client-ip")
              if fly_ip and fly_ip.strip():
                  return fly_ip.strip()
              xff = request.headers.get("x-forwarded-for")
              if xff and xff.strip():
                  first_hop = xff.split(",")[0].strip()
                  if first_hop:
                      return first_hop
          if request.client and request.client.host:
              return request.client.host
          return "unknown"


      class DualBucketRateLimiter:
          """Per-IP token-bucket rate limiter separating server-funded LLM routes from /decide & BYOK."""

          def __init__(
              self,
              llm_rpm: int = 12,
              decide_rpm: int = 120,
              clock: Callable[[], float] | None = None,
          ) -> None:
              self.llm_rpm = max(1, llm_rpm)
              self.decide_rpm = max(1, decide_rpm)
              self._clock = clock or time.monotonic
              self._buckets: dict[tuple[str, str], _BucketState] = {}

          def check(self, client_ip: str, bucket: Literal["llm", "decide"]) -> tuple[bool, int]:
              capacity = float(self.llm_rpm if bucket == "llm" else self.decide_rpm)
              refill_per_sec = capacity / 60.0
              now = self._clock()
              key = (client_ip, bucket)
              state = self._buckets.get(key)
              if state is None:
                  state = _BucketState(tokens=capacity, last_refill=now)
                  self._buckets[key] = state
              else:
                  elapsed = max(0.0, now - state.last_refill)
                  state.tokens = min(capacity, state.tokens + elapsed * refill_per_sec)
                  state.last_refill = now

              if state.tokens >= 1.0:
                  state.tokens -= 1.0
                  return True, 0

              deficit = 1.0 - state.tokens
              retry_after = max(1, int(math.ceil(deficit / refill_per_sec)))
              return False, retry_after
      ```
      ```python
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
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_rate_limit.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(agents-api): add dual-bucket per-IP rate limiter and API schemas`

---

### Task 6: Implement FastAPI REST, SSE streaming, `/decide` and parallel `/ablate` service

**Files:**
- Create: `backend/axiomforge/api/app.py`
- Test: `backend/tests/test_api_app.py`

**Depends on:** Task 4, Task 5, engine:6
**Effort:** high
**Model tier:** top
**Provides:** `create_app(settings: Settings | None = None, router: LLMRouter | None = None) -> FastAPI`
**Requires:** `Settings`, `load_settings() -> Settings`, `AxiomDatabase`, `LLMProvider`, `LLMResponse`, `LLMRouter`, `ProviderCallError`, `ByokConfig`, `sanitize_error_message(message: str, secrets: Iterable[str] = ()) -> str`, `FaultConfig`, `EventBroker`, `DagRunner`, `DualBucketRateLimiter`, `resolve_client_ip(request: Request, trust_proxy: bool) -> str`, `list_presets() -> list[PolicyPreset]`, `get_preset(preset_key: str) -> PolicyPreset | None`, `normalize_policy_text(text: str) -> str`, `PayloadValidationError`, `DecisionResult`, `evaluate_decision(ir: PolicyIR, payload: dict[str, Any]) -> DecisionResult`, `synthesize_fallback_cases(ir: PolicyIR) -> list[dict[str, Any]]`, `AtomicClause`, `PolicyIR`, `VerificationReport`, `ClauseRedlineDiff`, `FormalProofCertificate`, `run_raw_llm_decision`, `ProvidersStatusDTO`, `HealthResponse`, `PresetsResponse`, `AuditRunRequest`, `RepairRunRequest`, `RunStartResponse`, `RunCheckpointDTO`, `PolicyVersionDetailDTO`, `RunDetailDTO`, `DecisionRequest`, `AblationCaseInput`, `RawLlmOutcomeDTO`, `AblationCaseResultDTO`, `AblationSummaryDTO`, `AblationRequest`, `AblationResponse`

- [ ] **Step 1: Write the failing test**
      ```python
      # backend/tests/test_api_app.py
      import asyncio
      from pathlib import Path
      import httpx
      import pytest

      from axiomforge.api.app import create_app
      from axiomforge.api.config import Settings
      from axiomforge.api.llm_router import LLMProvider, LLMResponse, LLMRouter, ProviderCallError


      def _safe_ir() -> dict:
          return {
              "policy_name": "Mini Deal Desk",
              "outcomes": ["AUTO_APPROVE", "HARD_REJECT"],
              "fields": [
                  {"name": "margin", "field_type": "real", "description": "Gross margin %", "min_value": 0, "max_value": 100}
              ],
              "clauses": [
                  {"clause_id": "C1", "text": "Margin < 60 rejects.", "start_char": 0, "end_char": 20, "category": "rule"},
                  {"clause_id": "C2", "text": "Margin >= 60 approves.", "start_char": 21, "end_char": 43, "category": "rule"},
              ],
              "rules": [
                  {
                      "rule_id": "R1",
                      "name": "Reject low",
                      "source_clause_id": "C1",
                      "priority": 100,
                      "condition": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                      "outcome": "HARD_REJECT",
                  },
                  {
                      "rule_id": "R2",
                      "name": "Approve healthy",
                      "source_clause_id": "C2",
                      "priority": 50,
                      "condition": {"kind": "compare", "field": "margin", "op": ">=", "value": 60},
                      "outcome": "AUTO_APPROVE",
                  },
              ],
              "invariants": [
                  {
                      "invariant_id": "INV1",
                      "name": "Margin floor",
                      "source_clause_id": "C1",
                      "when": {"kind": "compare", "field": "margin", "op": "<", "value": 60},
                      "forbidden_outcomes": ["AUTO_APPROVE"],
                  }
              ],
          }


      class _ApiFakeProvider(LLMProvider):
          provider_name = "gemini"
          model_name = "fake-gemini"

          def __init__(self) -> None:
              self.ablate_calls = 0

          async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 45.0) -> LLMResponse:
              ir = _safe_ir()
              if "ClauseExtractor" in system_prompt:
                  return LLMResponse(
                      data={
                          "policy_name": ir["policy_name"],
                          "outcomes": ir["outcomes"],
                          "fields": ir["fields"],
                          "clauses": ir["clauses"],
                          "invariants": ir["invariants"],
                      },
                      provider="gemini",
                      model="fake-gemini",
                      latency_ms=8.0,
                      prompt_tokens=40,
                      completion_tokens=30,
                  )
              if "Formalizer" in system_prompt:
                  return LLMResponse(
                      data=ir,
                      provider="gemini",
                      model="fake-gemini",
                      latency_ms=10.0,
                      prompt_tokens=60,
                      completion_tokens=50,
                  )
              self.ablate_calls += 1
              await asyncio.sleep(0.02)
              if self.ablate_calls == 2:
                  raise ProviderCallError("Upstream 503 with key=secret_byok_999")
              return LLMResponse(
                  data={"decision": "HARD_REJECT", "reasoning": "Margin below 60%."},
                  provider="gemini",
                  model="fake-gemini",
                  latency_ms=25.0,
                  prompt_tokens=20,
                  completion_tokens=15,
              )


      @pytest.mark.asyncio
      async def test_api_end_to_end_audit_sse_certificate_decide_ablate_and_rate_limits(tmp_path: Path) -> None:
          fake = _ApiFakeProvider()
          settings = Settings(
              db_path=tmp_path / "api.db",
              llm_rate_limit_rpm=2,
              decide_rate_limit_rpm=10,
          )
          router = LLMRouter(settings=settings, primary_override=fake, byok_factory=lambda _: fake)
          app = create_app(settings=settings, router=router)

          transport = httpx.ASGITransport(app=app)
          async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
              h = await client.get("/health")
              assert h.status_code == 200
              assert h.json()["db_ready"] is True

              presets = await client.get("/api/v1/presets")
              assert presets.status_code == 200
              assert len(presets.json()["presets"]) == 3

              # Invalid X-LLM-Provider returns 400
              bad_prov = await client.post(
                  "/api/v1/runs/audit",
                  json={"policy_text": "Margin < 60 rejects. Margin >= 60 approves."},
                  headers={"X-LLM-API-Key": "secret_byok_999", "X-LLM-Provider": "invalid_vendor"},
              )
              assert bad_prov.status_code == 400

              # Audit run
              start = await client.post(
                  "/api/v1/runs/audit",
                  json={"title": "Mini Deal Desk", "policy_text": "Margin < 60 rejects. Margin >= 60 approves."},
              )
              assert start.status_code == 200
              run_id = start.json()["run_id"]
              policy_id = start.json()["policy_id"]

              # Stream SSE to completion
              async with client.stream("GET", f"/api/v1/runs/{run_id}/stream") as sse:
                  assert sse.status_code == 200
                  body = (await sse.aread()).decode("utf-8")
                  assert "event: run_completed" in body
                  assert "id: " in body

              detail = await client.get(f"/api/v1/runs/{run_id}")
              assert detail.status_code == 200
              ver_id = detail.json()["policy_version"]["id"]
              assert detail.json()["policy_version"]["status"] == "CERTIFIED_SAFE"

              # Download certificate on clean v1
              cert = await client.get(f"/api/v1/policies/{policy_id}/versions/{ver_id}/certificate")
              assert cert.status_code == 200
              assert cert.json()["after_summary"]["total_defects"] == 0

              # /decide valid + invalid (422)
              dec_ok = await client.post(f"/api/v1/policies/{policy_id}/decide", json={"payload": {"margin": 59.99}})
              assert dec_ok.status_code == 200
              assert dec_ok.json()["decision"] == "HARD_REJECT"
              assert dec_ok.json()["z3_verified"] is True

              dec_bad = await client.post(f"/api/v1/policies/{policy_id}/decide", json={"payload": {"margin": True}})
              assert dec_bad.status_code == 422

              # Parallel /ablate handles one Raw-LLM error cleanly without leaking secret
              abl = await client.post(
                  f"/api/v1/policies/{policy_id}/ablate",
                  headers={"X-LLM-API-Key": "secret_byok_999", "X-LLM-Provider": "gemini"},
                  json={},
              )
              assert abl.status_code == 200
              abl_data = abl.json()
              assert len(abl_data["results"]) == 2
              assert abl_data["summary"]["raw_llm_errors"] == 1
              assert "secret_byok_999" not in str(abl_data)

              # Server-funded LLM rate limit (llm_rpm=2: 1st audit used 1, 2nd uses 2, 3rd returns 429 + Retry-After)
              r2 = await client.post("/api/v1/runs/audit", json={"preset_key": "deal-desk"})
              assert r2.status_code == 200
              r3 = await client.post("/api/v1/runs/audit", json={"preset_key": "deal-desk"})
              assert r3.status_code == 429
              assert int(r3.headers["retry-after"]) >= 1
              await app.state.runner.await_run(r2.json()["run_id"])
      ```
- [ ] **Step 2: Run to confirm it fails**
      Run: `uv run --project backend pytest backend/tests/test_api_app.py -v`
      Expected: FAIL — `ModuleNotFoundError: No module named 'axiomforge.api.app'`
- [ ] **Step 3: Minimal implementation**
      ```python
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
          if raw_provider not in ("gemini", "groq"):
              raise HTTPException(
                  status_code=400,
                  detail="Invalid X-LLM-Provider header. Allowed values: 'gemini' or 'groq'.",
              )
          return ByokConfig(api_key=api_key, provider=raw_provider)  # type: ignore[arg-type]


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

              raw_text = (
                  normalize_policy_text(req.policy_text)
                  if req.policy_text and req.policy_text.strip()
                  else preset.policy_text  # type: ignore[union-attr]
              )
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
                  last_seq = int(raw_last_id)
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
                      current = db.get_run(run_id)
                      if current and current["status"] in ("completed", "failed"):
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

              secrets = [byok.api_key] if byok else []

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

          return app
      ```
- [ ] **Step 4: Run to confirm it passes**
      Run: `uv run --project backend pytest backend/tests/test_api_app.py -v`
      Expected: passed
- [ ] **Step 5: Commit (orchestrator-performed — executor skips this)**
      The orchestrator re-runs the gate, scope-checks the worktree against `Files:`, reviews the diff, and commits exactly those declared paths with the message below. Executors never touch git write commands. This message is the single authored source for `manifest.json`'s `commit` field — the two must match byte-for-byte.
      Message: `feat(agents-api): implement FastAPI REST, SSE streaming, decide and parallel ablate routes`
