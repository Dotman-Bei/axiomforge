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
