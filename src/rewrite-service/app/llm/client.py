from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import httpx

from app.llm.trace import reflects_credential, send_recorded

MODEL_METADATA_TIMEOUT_SECONDS = 15


@dataclass(frozen=True)
class ModelResponse:
    text: str
    model_name: str
    model_digest: str | None
    runtime_version: str | None
    attempt_id: str | None = None


class ModelClient(Protocol):
    def generate(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        timeout_seconds: int,
    ) -> ModelResponse: ...

    def list_models(
        self,
        *,
        timeout_seconds: int = MODEL_METADATA_TIMEOUT_SECONDS,
    ) -> list[dict[str, Any]]: ...


class OllamaModelClient:
    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    def generate(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        timeout_seconds: int,
    ) -> ModelResponse:
        with httpx.Client(timeout=timeout_seconds) as client:
            response = client.post(
                f"{self._base_url}/api/generate",
                json={
                    "model": model,
                    "system": system_prompt,
                    "prompt": user_prompt,
                    "stream": False,
                    "options": {"temperature": temperature},
                },
            )
            response.raise_for_status()
            payload = response.json()

        return ModelResponse(
            text=str(payload.get("response", "")),
            model_name=str(payload.get("model", model)),
            model_digest=self._resolve_digest(
                model,
                timeout_seconds=_metadata_timeout(timeout_seconds),
            ),
            runtime_version=self._runtime_version(
                timeout_seconds=_metadata_timeout(timeout_seconds),
            ),
        )

    def list_models(
        self,
        *,
        timeout_seconds: int = MODEL_METADATA_TIMEOUT_SECONDS,
    ) -> list[dict[str, Any]]:
        with httpx.Client(timeout=timeout_seconds) as client:
            response = client.get(f"{self._base_url}/api/tags")
            response.raise_for_status()
            payload = response.json()
        models = payload.get("models", [])
        return models if isinstance(models, list) else []

    def _resolve_digest(self, model: str, *, timeout_seconds: int) -> str | None:
        try:
            for item in self.list_models(timeout_seconds=timeout_seconds):
                if item.get("name") == model:
                    digest = item.get("digest")
                    return str(digest) if digest else None
        except Exception:
            return None
        return None

    def _runtime_version(self, *, timeout_seconds: int) -> str | None:
        try:
            with httpx.Client(timeout=timeout_seconds) as client:
                response = client.get(f"{self._base_url}/api/version")
                response.raise_for_status()
                version = response.json().get("version")
                return f"ollama {version}" if version else "ollama"
        except Exception:
            return None


def omlx_replay(provider: str) -> bool:
    return provider.lower() == "omlx" and os.environ.get("OMLX_MODE") == "replay"


class OmlxModelClient:
    """OpenAI-compatible oMLX. Only the final assistant text is a proposed rewrite."""

    def __init__(self) -> None:
        self._base_url = os.environ.get("OMLX_BASE_URL", "").rstrip("/")
        self._key_file = os.environ.get("OMLX_API_KEY_FILE", "")

    def _client(self, timeout: int) -> httpx.Client:
        if omlx_replay("omlx"):
            raise ValueError("Network access disabled during oMLX replay")
        if not self._base_url or not self._key_file:
            raise ValueError("OMLX_BASE_URL and OMLX_API_KEY_FILE are required")
        key = Path(self._key_file).read_text(encoding="utf-8-sig").strip()
        if not key:
            raise ValueError("Empty oMLX API key")
        return httpx.Client(
            base_url=self._base_url,
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
            trust_env=False,
        )

    def generate(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        timeout_seconds: int,
    ) -> ModelResponse:
        with self._client(timeout_seconds) as client:
            request = client.build_request(
                "POST",
                "chat/completions",
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": temperature,
                    "max_tokens": int(os.environ.get("OMLX_MAX_TOKENS", "8192")),
                    "stream": False,
                    "chat_template_kwargs": {"enable_thinking": False},
                },
            )
            response, attempt_id = send_recorded(client, request, system_prompt, user_prompt)
            response.raise_for_status()
            payload = response.json()
        choice = payload["choices"][0]
        if choice.get("finish_reason") != "stop":
            raise ValueError("Incomplete oMLX response")
        content = choice["message"].get("content")
        if not isinstance(content, str):
            raise ValueError("Missing oMLX answer")
        text = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
        if not text or "<think>" in text or "</think>" in text:
            raise ValueError("Missing final oMLX answer")
        return ModelResponse(
            text=text,
            model_name=payload.get("model") or model,
            model_digest=None,
            runtime_version=os.environ.get("OMLX_VERSION", "omlx"),
            attempt_id=attempt_id,
        )

    def list_models(
        self,
        *,
        timeout_seconds: int = MODEL_METADATA_TIMEOUT_SECONDS,
    ) -> list[dict[str, Any]]:
        with self._client(timeout_seconds) as client:
            response = client.get("models")
            response.raise_for_status()
            if reflects_credential(response.request, response.content):
                raise ValueError("oMLX returned credentials")
            return [{"name": item["id"]} for item in response.json()["data"]]


def model_client(provider: str, ollama_url: str) -> ModelClient:
    if provider == "omlx":
        return OmlxModelClient()
    if provider == "ollama":
        return OllamaModelClient(ollama_url)
    raise ValueError(f"Unknown model provider: {provider}")


def _metadata_timeout(generation_timeout_seconds: int) -> int:
    return max(
        MODEL_METADATA_TIMEOUT_SECONDS,
        min(generation_timeout_seconds, 60),
    )
