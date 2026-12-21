from __future__ import annotations

import json
from unittest.mock import patch

import httpx
import pytest

from app.llm.client import OmlxModelClient
from app.llm.prompt_builder import prompt_digest
from app.llm.recording import recorded_response
from app.llm.trace import token_counts


@pytest.fixture
def traces(tmp_path, monkeypatch):
    folder = tmp_path / "records"
    folder.mkdir()
    key = tmp_path / "key"
    key.write_text("test-api-key-xyz")
    monkeypatch.setenv("OMLX_API_KEY_FILE", str(key))
    monkeypatch.setenv("OMLX_BASE_URL", "http://localhost:8000/v1")
    monkeypatch.setenv("OMLX_MODE", "capture")
    monkeypatch.setenv("OMLX_RECORD_DIR", str(folder))
    monkeypatch.setenv("OMLX_RUN_ID", "first")
    return folder


def call(handler):
    def generate():
        client = httpx.Client
        with patch("app.llm.client.httpx.Client", side_effect=lambda **kw: client(
            transport=httpx.MockTransport(handler), **kw
        )):
            return OmlxModelClient().generate(
                model="m", system_prompt="rules", user_prompt="SELECT 1;",
                temperature=0.5, timeout_seconds=5,
            )

    return recorded_response(
        model="m", sql="SELECT 1;", temperature=0.5, version="v",
        prompt_hash=prompt_digest("rules", "SELECT 1;"), generate=generate,
    )[0]


def test_bodies_usage_and_replay(traces, monkeypatch):
    seen = []
    payload = {
        "choices": [{"message": {"content": "  NO_OPTIMIZATION\n"}, "finish_reason": "stop"}],
        "usage": {
            "prompt_tokens": 44, "completion_tokens": 12, "total_tokens": 56,
            "prompt_tokens_details": {"cached_tokens": 17},
            "completion_tokens_details": {"reasoning_tokens": 9}, "vendor_detail": 23,
        },
    }
    raw = json.dumps(payload, indent=3).encode() + b"\n"

    def handler(request):
        seen.append(request.content)
        return httpx.Response(200, content=raw, headers={"x-test-secret": "private-header"})

    result = call(handler)
    assert result.text == "NO_OPTIMIZATION"
    folder = traces / "raw" / result.attempt_id
    assert (folder / "request.json").read_bytes() == seen[0]
    assert (folder / "response.json").read_bytes() == raw
    assert json.loads(seen[0])["messages"][1]["content"] == "SELECT 1;"
    meta = json.loads((folder / "usage.json").read_text())
    assert meta["cached_tokens"] == 17 and meta["reasoning_tokens"] == 9
    assert meta["http_status"] == 200 and meta["finish_reason"] == "stop"
    assert (meta["input_tokens"], meta["output_tokens"], meta["total_tokens"]) == (44, 12, 56)
    before = {p.name: p.read_bytes() for p in folder.iterdir() if p.is_file()}
    for mode in ("resume", "replay"):
        monkeypatch.setenv("OMLX_MODE", mode)
        monkeypatch.setenv("OMLX_RUN_ID", mode)
        assert call(handler).attempt_id == result.attempt_id
    assert len(seen) == 1
    assert {p.name: p.read_bytes() for p in folder.iterdir() if p.is_file()} == before
    assert list((traces / "raw").iterdir()) == [folder]
    for p in traces.rglob("*"):
        if p.is_file():
            assert b"test-api-key-xyz" not in p.read_bytes()
            assert b"private-header" not in p.read_bytes()


def test_incomplete_and_error_attempts_are_retained(traces, monkeypatch):
    def truncated(request):
        return httpx.Response(200, json={
            "choices": [{"finish_reason": "length"}],
            "usage": {"prompt_tokens": 9, "completion_tokens": 7},
        })

    def failed(request):
        return httpx.Response(503, content=b"error with test-api-key-xyz")

    def timeout(request):
        raise httpx.ReadTimeout("no response", request=request)

    with pytest.raises(ValueError, match="Incomplete"):
        call(truncated)
    monkeypatch.setenv("OMLX_MODE", "resume")
    with pytest.raises(httpx.HTTPStatusError):
        call(failed)
    with pytest.raises(httpx.ReadTimeout):
        call(timeout)
    assert not list(traces.glob("*.json"))
    rows = {r["status"]: r for p in traces.glob("raw/*/usage.json")
            for r in [json.loads(p.read_text())]}
    assert len(rows) == 3
    assert sum(row["total_tokens"] is None for row in rows.values()) == 2
    assert rows["incomplete"]["total_tokens"] == 16
    assert rows["transport_error"]["total_tokens"] is None
    assert rows["http_error"]["redacted"] is True
    assert all(b"test-api-key-xyz" not in p.read_bytes() for p in traces.rglob("*.json"))


def test_unknown_counts_stay_unknown():
    assert token_counts({"input_tokens": 4, "output_tokens": 0})["total_tokens"] == 4
    assert token_counts({"prompt_tokens": 0})["total_tokens"] is None
    assert token_counts({"completion_tokens": -1})["output_tokens"] is None
    assert token_counts(None)["total_tokens"] is None


@pytest.mark.parametrize("escaped", [False, True])
def test_success_reflecting_credentials_is_rejected(traces, escaped):
    def reflected(request):
        content = json.dumps({
            "choices": [{"message": {"content": "SELECT 'test-api-key-xyz'"},
                         "finish_reason": "stop"}],
        })
        if escaped:
            content = content.replace("test-api-key-xyz", r"\u0074est-api-key-xyz")
        return httpx.Response(200, content=content.encode())

    with pytest.raises(ValueError, match="returned credentials"):
        call(reflected)
    assert not list(traces.glob("*.json"))
    meta = json.loads(next(traces.glob("raw/*/usage.json")).read_text())
    assert meta["redacted"] and meta["status"] == "rejected"
    for path in traces.rglob("*.json"):
        assert "test-api-key-xyz" not in json.dumps(json.loads(path.read_text()))


def test_rejected_response_cannot_copy_credential_into_metadata(traces):
    def reflected(request):
        return httpx.Response(503, json={"choices": [{"finish_reason": "test-api-key-xyz"}]})

    with pytest.raises(httpx.HTTPStatusError):
        call(reflected)
    meta = json.loads(next(traces.glob("raw/*/usage.json")).read_text())
    assert meta["redacted"] and meta["status"] == "http_error"
    assert all(b"test-api-key-xyz" not in p.read_bytes() for p in traces.rglob("*.json"))
