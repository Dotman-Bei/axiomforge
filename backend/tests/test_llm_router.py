# backend/tests/test_llm_router.py
import asyncio
import inspect
from typing import Any

import httpx
import pytest

from axiomforge.api.config import Settings
from axiomforge.api.llm_router import (
    ByokConfig,
    GeminiAdapter,
    GroqAdapter,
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

    async def complete_json(self, system_prompt: str, user_prompt: str, timeout_s: float = 90.0) -> LLMResponse:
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


class _FakeHTTPResponse:
    def __init__(self, status_code: int, payload: dict[str, Any] | None = None, text: str = "") -> None:
        self.status_code = status_code
        self._payload = payload or {}
        self.text = text

    def json(self) -> dict[str, Any]:
        return self._payload


def _gemini_ok_response(content: str = '{"ok": true}') -> _FakeHTTPResponse:
    return _FakeHTTPResponse(
        200,
        payload={
            "candidates": [{"content": {"parts": [{"text": content}]}}],
            "usageMetadata": {"promptTokenCount": 7, "candidatesTokenCount": 3},
        },
    )


def _groq_ok_response(content: str = '{"ok": true}') -> _FakeHTTPResponse:
    return _FakeHTTPResponse(
        200,
        payload={
            "choices": [{"message": {"content": content}}],
            "usage": {"prompt_tokens": 8, "completion_tokens": 4},
        },
    )


def _install_fake_async_client(
    monkeypatch: pytest.MonkeyPatch,
    responses: list[_FakeHTTPResponse],
) -> tuple[list[Any], list[dict[str, Any]]]:
    timeouts: list[Any] = []
    requests: list[dict[str, Any]] = []
    queue = list(responses)

    class _FakeAsyncClient:
        def __init__(self, *args: Any, timeout: Any = None, **kwargs: Any) -> None:
            timeouts.append(timeout)

        async def __aenter__(self) -> "_FakeAsyncClient":
            return self

        async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
            return None

        async def post(self, url: str, headers: dict[str, str], json: dict[str, Any]) -> _FakeHTTPResponse:
            requests.append({"url": url, "headers": headers, "json": json})
            assert queue, "Unexpected extra HTTP POST call"
            return queue.pop(0)

    monkeypatch.setattr(httpx, "AsyncClient", _FakeAsyncClient)
    return timeouts, requests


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
    primary = _FakeProvider("gemini", "gemini-3.5-flash-lite", fail_times=3, secret_echo="secret_primary_999")
    secondary = _FakeProvider("groq", "openai/gpt-oss-120b")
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
    failing_byok = _FakeProvider("gemini", "gemini-3.5-flash-lite", fail_times=5, secret_echo=byok_key)
    router = LLMRouter(
        settings=Settings(),
        byok_factory=lambda cfg: failing_byok,
    )
    with pytest.raises(ProviderCallError) as exc_info:
        await router.complete_json("sys", "usr", byok=ByokConfig(api_key=byok_key, provider="gemini"))
    assert byok_key not in str(exc_info.value)
    assert "[REDACTED]" in str(exc_info.value)


def test_default_model_ids_updated() -> None:
    assert GeminiAdapter("test-key").model_name == "gemini-3.5-flash-lite"
    assert GroqAdapter("test-key").model_name == "openai/gpt-oss-120b"


@pytest.mark.asyncio
async def test_default_timeout_is_90_seconds(monkeypatch: pytest.MonkeyPatch) -> None:
    for cls in (LLMProvider, GeminiAdapter, GroqAdapter, LLMRouter):
        sig = inspect.signature(cls.complete_json)
        assert sig.parameters["timeout_s"].default == 90.0

    gemini_timeouts, _ = _install_fake_async_client(monkeypatch, [_gemini_ok_response()])
    await GeminiAdapter("test-gemini-key").complete_json("sys", "usr")
    assert gemini_timeouts == [90.0]

    groq_timeouts, _ = _install_fake_async_client(monkeypatch, [_groq_ok_response()])
    await GroqAdapter("test-groq-key").complete_json("sys", "usr")
    assert groq_timeouts == [90.0]


@pytest.mark.asyncio
@pytest.mark.parametrize("model_name", ["gemini-3.5-flash-lite", "gemini-3-flash-preview"])
async def test_gemini_3_includes_minimal_thinking_config(
    monkeypatch: pytest.MonkeyPatch,
    model_name: str,
) -> None:
    _, requests = _install_fake_async_client(monkeypatch, [_gemini_ok_response()])
    await GeminiAdapter("test-key", model_name=model_name).complete_json("sys", "usr")
    assert len(requests) == 1
    gen_cfg = requests[0]["json"]["generationConfig"]
    assert gen_cfg["responseMimeType"] == "application/json"
    assert gen_cfg["temperature"] == 0.1
    assert gen_cfg["thinkingConfig"] == {"thinkingLevel": "MINIMAL"}


@pytest.mark.asyncio
async def test_gemini_non_3_omits_thinking_config(monkeypatch: pytest.MonkeyPatch) -> None:
    _, requests = _install_fake_async_client(monkeypatch, [_gemini_ok_response()])
    await GeminiAdapter("test-key", model_name="gemini-2.0-flash").complete_json("sys", "usr")
    assert len(requests) == 1
    gen_cfg = requests[0]["json"]["generationConfig"]
    assert gen_cfg["responseMimeType"] == "application/json"
    assert gen_cfg["temperature"] == 0.1
    assert "thinkingConfig" not in gen_cfg


@pytest.mark.asyncio
async def test_gemini_transient_503_retries_once_without_failover(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sleep_calls: list[float] = []

    async def _fake_sleep(delay: float) -> None:
        sleep_calls.append(delay)

    monkeypatch.setattr(asyncio, "sleep", _fake_sleep)
    timeouts, requests = _install_fake_async_client(
        monkeypatch,
        [
            _FakeHTTPResponse(503, text="Service temporarily unavailable"),
            _gemini_ok_response('{"recovered": true}'),
        ],
    )
    primary = GeminiAdapter("secret_gem_key_12345", model_name="gemini-3.5-flash-lite")
    secondary = _FakeProvider("groq", "openai/gpt-oss-120b")
    router = LLMRouter(
        settings=Settings(gemini_api_key="secret_gem_key_12345", groq_api_key="secret_groq_key"),
        primary_override=primary,
        secondary_override=secondary,
    )

    resp = await router.complete_json("sys", "usr")
    assert resp.provider == "gemini"
    assert resp.data == {"recovered": True}
    assert resp.failover_used is False
    assert secondary.calls == 0
    assert len(requests) == 2
    assert len(sleep_calls) == 1
    assert sleep_calls[0] == pytest.approx(0.75)
    assert all(t == 90.0 for t in timeouts)


@pytest.mark.asyncio
async def test_gemini_persistent_503_fails_after_one_retry_and_triggers_failover(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sleep_calls: list[float] = []

    async def _fake_sleep(delay: float) -> None:
        sleep_calls.append(delay)

    monkeypatch.setattr(asyncio, "sleep", _fake_sleep)
    secret = "AIzaSyPersistent503Key99999"
    timeouts, requests = _install_fake_async_client(
        monkeypatch,
        [
            _FakeHTTPResponse(503, text=f"overloaded key={secret}"),
            _FakeHTTPResponse(503, text=f"still overloaded {secret}"),
        ],
    )
    primary = GeminiAdapter(secret, model_name="gemini-3.5-flash-lite", retry_backoff_s=0.0)
    secondary = _FakeProvider("groq", "openai/gpt-oss-120b")
    router = LLMRouter(
        settings=Settings(gemini_api_key=secret, groq_api_key="secret_groq_key"),
        primary_override=primary,
        secondary_override=secondary,
    )

    resp = await router.complete_json("sys", "usr")
    assert resp.provider == "groq"
    assert resp.failover_used is True
    assert secondary.calls == 1
    assert len(requests) == 2
    assert sleep_calls == [0.0]
    assert secret not in (resp.failover_reason or "")
    assert "503" in (resp.failover_reason or "")
    assert all(t == 90.0 for t in timeouts)


@pytest.mark.asyncio
@pytest.mark.parametrize("status_code", [400, 429, 500])
async def test_gemini_non_503_http_error_does_not_retry_and_scrubs_key(
    monkeypatch: pytest.MonkeyPatch,
    status_code: int,
) -> None:
    sleep_calls: list[float] = []

    async def _fake_sleep(delay: float) -> None:
        sleep_calls.append(delay)

    monkeypatch.setattr(asyncio, "sleep", _fake_sleep)
    secret = "AIzaSyNonRetryKey123456789"
    _, requests = _install_fake_async_client(
        monkeypatch,
        [_FakeHTTPResponse(status_code, text=f"error echoing {secret}")],
    )
    adapter = GeminiAdapter(secret, model_name="gemini-3.5-flash-lite")

    with pytest.raises(ProviderCallError) as exc_info:
        await adapter.complete_json("sys", "usr")

    assert len(requests) == 1
    assert sleep_calls == []
    assert secret not in str(exc_info.value)
    assert "[REDACTED]" in str(exc_info.value)
    assert str(status_code) in str(exc_info.value)
