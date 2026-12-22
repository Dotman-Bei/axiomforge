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
