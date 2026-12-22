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
