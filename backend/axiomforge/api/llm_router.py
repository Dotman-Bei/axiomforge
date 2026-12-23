# backend/axiomforge/api/llm_router.py
from __future__ import annotations

import asyncio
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
        timeout_s: float = 90.0,
    ) -> LLMResponse: ...


def sanitize_error_message(message: str, secrets: Iterable[str] = ()) -> str:
    """Scrub explicit secrets, auth headers, query keys, and provider key prefixes."""
    cleaned = message
    for secret in sorted((s for s in secrets if s and len(s) >= 4), key=len, reverse=True):
        cleaned = cleaned.replace(secret, "[REDACTED]")
    cleaned = _BEARER_RE.sub(r"\1[REDACTED]", cleaned)
    cleaned = _GOOG_HDR_RE.sub(r"\1[REDACTED]", cleaned)
    cleaned = _QUERY_KEY_RE.sub(r"\1[REDACTED]", cleaned)
    cleaned = _PREFIX_TOKEN_RE.sub("[REDACTED]", cleaned)
    return cleaned[:600]


def _parse_json_object(raw_text: str) -> dict[str, Any]:
    if not isinstance(raw_text, str):
        raise ProviderCallError("Expected text JSON object from LLM provider")
    stripped = _FENCE_RE.sub("", raw_text.strip()).strip()
    parsed = json.loads(stripped)
    if not isinstance(parsed, dict):
        raise ProviderCallError("Expected a JSON object from LLM provider")
    return parsed


class GeminiAdapter:
    provider_name = "gemini"

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-3.5-flash-lite",
        retry_backoff_s: float = 0.75,
    ) -> None:
        self._api_key = api_key
        self.model_name = model_name
        self._retry_backoff_s = retry_backoff_s

    async def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        timeout_s: float = 90.0,
    ) -> LLMResponse:
        t0 = time.perf_counter_ns()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self._api_key,
        }
        generation_config: dict[str, Any] = {
            "responseMimeType": "application/json",
            "temperature": 0.1,
        }
        if self.model_name.startswith("gemini-3"):
            generation_config["thinkingConfig"] = {"thinkingLevel": "MINIMAL"}
        body = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": generation_config,
        }
        resp: httpx.Response | None = None
        async with httpx.AsyncClient(timeout=timeout_s) as client:
            for attempt in range(2):
                try:
                    resp = await client.post(url, headers=headers, json=body)
                except httpx.TimeoutException as exc:
                    raise ProviderTimeoutError(
                        sanitize_error_message(f"Gemini request timed out: {exc}", [self._api_key])
                    ) from exc
                except httpx.HTTPError as exc:
                    raise ProviderCallError(
                        sanitize_error_message(f"Gemini network error: {exc}", [self._api_key])
                    ) from exc
                if resp.status_code == 503 and attempt == 0:
                    await asyncio.sleep(self._retry_backoff_s)
                    continue
                break
        assert resp is not None

        if resp.status_code >= 400:
            raise ProviderCallError(
                sanitize_error_message(
                    f"Gemini HTTP {resp.status_code}: {resp.text[:1024]}",
                    [self._api_key],
                )
            )
        try:
            payload = resp.json()
            text = payload["candidates"][0]["content"]["parts"][0]["text"]
            data = _parse_json_object(text)
            raw_usage = payload.get("usageMetadata")
            usage = raw_usage if isinstance(raw_usage, dict) else {}
            prompt_tokens = int(usage.get("promptTokenCount") or 0)
            completion_tokens = int(usage.get("candidatesTokenCount") or 0)
        except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise ProviderCallError(
                sanitize_error_message(f"Gemini malformed JSON response: {exc}", [self._api_key])
            ) from exc

        elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
        return LLMResponse(
            data=data,
            provider=self.provider_name,
            model=self.model_name,
            latency_ms=elapsed_ms,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        )


class GroqAdapter:
    provider_name = "groq"

    def __init__(self, api_key: str, model_name: str = "openai/gpt-oss-120b") -> None:
        self._api_key = api_key
        self.model_name = model_name

    async def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        timeout_s: float = 90.0,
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
                    f"Groq HTTP {resp.status_code}: {resp.text[:1024]}",
                    [self._api_key],
                )
            )
        try:
            payload = resp.json()
            text = payload["choices"][0]["message"]["content"]
            data = _parse_json_object(text)
            raw_usage = payload.get("usage")
            usage = raw_usage if isinstance(raw_usage, dict) else {}
            prompt_tokens = int(usage.get("prompt_tokens") or 0)
            completion_tokens = int(usage.get("completion_tokens") or 0)
        except (KeyError, IndexError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise ProviderCallError(
                sanitize_error_message(f"Groq malformed JSON response: {exc}", [self._api_key])
            ) from exc

        elapsed_ms = round((time.perf_counter_ns() - t0) / 1_000_000, 2)
        return LLMResponse(
            data=data,
            provider=self.provider_name,
            model=self.model_name,
            latency_ms=elapsed_ms,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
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
        self._primary: LLMProvider | None = (
            primary_override
            if primary_override is not None
            else (
                GeminiAdapter(settings.gemini_api_key, settings.gemini_model)
                if settings.gemini_api_key
                else None
            )
        )
        self._secondary: LLMProvider | None = (
            secondary_override
            if secondary_override is not None
            else (
                GroqAdapter(settings.groq_api_key, settings.groq_model)
                if settings.groq_api_key
                else None
            )
        )
        self._byok_factory = byok_factory if byok_factory is not None else self._default_byok_factory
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
        timeout_s: float = 90.0,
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
            except Exception as exc:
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
