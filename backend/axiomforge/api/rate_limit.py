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
