"""Local oMLX request traces. Keep the unparsed HTTP bodies separate from SQL candidates."""

from __future__ import annotations

import json
import os
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

from app.llm.prompt_builder import prompt_digest


def _count(obj: object, *names: str) -> int | None:
    if isinstance(obj, dict):
        for name in names:
            value = obj.get(name)
            if type(value) is int and value >= 0:
                return value
    return None


def token_counts(usage: object) -> dict[str, int | None]:
    fields = usage if isinstance(usage, dict) else {}
    inputs = _count(fields, "prompt_tokens", "input_tokens")
    outputs = _count(fields, "completion_tokens", "output_tokens")
    total = _count(fields, "total_tokens")
    if total is None and inputs is not None and outputs is not None:
        total = inputs + outputs
    cached = _count(fields, "cached_tokens", "cache_read_input_tokens")
    reasoning = _count(fields, "reasoning_tokens")
    if cached is None:
        details = fields.get("prompt_tokens_details") or fields.get("input_tokens_details")
        cached = _count(details, "cached_tokens")
    if reasoning is None:
        details = fields.get("completion_tokens_details") or fields.get("output_tokens_details")
        reasoning = _count(details, "reasoning_tokens", "thinking_tokens")
    return {
        "input_tokens": inputs,
        "output_tokens": outputs,
        "total_tokens": total,
        "cached_tokens": cached,
        "reasoning_tokens": reasoning,
    }


def _save(directory: Path, name: str, data: bytes) -> None:
    temporary = directory / (name + ".partial")
    temporary.write_bytes(data)
    temporary.replace(directory / name)


def reflects_credential(request: httpx.Request, content: bytes) -> bool:
    """Check both verbatim and JSON-escaped reflections before storing or using a body."""
    secret = request.headers.get("authorization", "").removeprefix("Bearer ")
    if not secret:
        return False
    if secret.encode() in content:
        return True
    if b"\\" not in content:
        return False
    try:
        return secret in json.dumps(json.loads(content), ensure_ascii=False)
    except (ValueError, UnicodeError):
        return False


def send_recorded(
    client: httpx.Client, request: httpx.Request, system: str, user: str
) -> tuple[httpx.Response, str | None]:
    if os.environ.get("OMLX_MODE") not in {"capture", "resume"}:
        response = client.send(request)
        if response.is_success and reflects_credential(request, response.content):
            raise ValueError("oMLX returned credentials")
        return response, None

    # A fresh ID per HTTP attempt, including retries of the same prompt.
    directory = Path(os.environ["OMLX_RECORD_DIR"]) / "raw" / uuid.uuid4().hex
    directory.mkdir(mode=0o700, parents=True)
    meta: dict[str, Any] = {
        "attempt_id": directory.name,
        "run_id": os.environ.get("OMLX_RUN_ID"),
        "prompt_hash": prompt_digest(system, user),
        "started_at": datetime.now(UTC).isoformat(),
        "status": "pending",
        "redacted": False,
        **token_counts(None),
    }

    def save_meta() -> None:
        _save(directory, "usage.json", json.dumps(meta, indent=2).encode())

    if reflects_credential(request, request.content):
        meta.update(status="rejected", redacted=True)
        save_meta()
        raise ValueError("oMLX request body contains credentials")
    _save(directory, "request.json", request.content)
    save_meta()
    try:
        response = client.send(request)
        meta.update(http_status=response.status_code, status="http_error")
        if reflects_credential(request, response.content):
            # Neither the final answer nor provider metadata may copy the reflected key.
            _save(directory, "response.json", b'{"redacted":true}')
            meta["redacted"] = True
            response.raise_for_status()
            meta["status"] = "rejected"
            raise ValueError("oMLX returned credentials")
        _save(directory, "response.json", response.content)
        try:
            payload = response.json()
        except (ValueError, UnicodeError):
            payload = None
        if isinstance(payload, dict):
            meta.update(token_counts(payload.get("usage")))
            choices = payload.get("choices")
            if isinstance(choices, list) and choices and isinstance(choices[0], dict):
                meta["finish_reason"] = choices[0].get("finish_reason")
        if response.is_success:
            meta["status"] = "received" if meta.get("finish_reason") == "stop" else "incomplete"
        return response, directory.name
    except httpx.RequestError as exc:
        meta.update(status="transport_error", error_type=type(exc).__name__)
        raise
    finally:
        meta["finished_at"] = datetime.now(UTC).isoformat()
        save_meta()
