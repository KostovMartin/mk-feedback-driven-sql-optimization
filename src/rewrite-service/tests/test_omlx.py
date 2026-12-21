import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

import httpx
import pytest

import app.main as service
from app.api.models import GenerateCandidatesRequest, GenerationConfig
from app.llm.client import ModelResponse, OmlxModelClient
from app.llm.generator import apply_llm_candidates
from app.llm.recording import recorded_response
from app.llm.response_parser import extract_sql_candidates


def test_omlx_ignore_reasoning_and_preserve_cte(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    key = tmp_path / "key"
    key.write_text("test-key\n")
    monkeypatch.setenv("OMLX_API_KEY_FILE", str(key))
    monkeypatch.setenv("OMLX_BASE_URL", "http://localhost:8000/v1")
    sql = "WITH s AS MATERIALIZED (SELECT 1) SELECT * FROM s;"

    def answer(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer test-key"
        body = json.loads(request.content)
        assert body["stream"] is False
        assert body["model"] == "test-model"
        msg = {"content": "<think>SELECT 2</think>" + sql, "reasoning_content": "SELECT 3"}
        return httpx.Response(200, json={"choices": [{"message": msg, "finish_reason": "stop"}]})

    client = httpx.Client
    with patch("app.llm.client.httpx.Client", side_effect=lambda **kw: client(
        transport=httpx.MockTransport(answer), **kw
    )):
        result = OmlxModelClient().generate(
            model="test-model", system_prompt="", user_prompt="",
            temperature=0.5, timeout_seconds=5,
        )
    assert extract_sql_candidates(result.text, 1) == [sql]


def test_replay_never_calls_model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("OMLX_RECORD_DIR", str(tmp_path))
    monkeypatch.setenv("OMLX_MODE", "capture")
    original = ModelResponse("NO_OPTIMIZATION", "m", None, "omlx test")
    generate = Mock(return_value=original)

    def call(sql: str, prompt_hash: str):
        return recorded_response(
            model="m", sql=sql, temperature=0.5, version="v",
            prompt_hash=prompt_hash, generate=generate,
        )

    assert call("SELECT 1", "sf1") == (original, "sf1")
    with pytest.raises(FileExistsError):
        call("SELECT 1", "sf1")
    monkeypatch.setenv("OMLX_MODE", "replay")
    result, prompt_hash = call("SELECT 1", "sf10")
    assert result.text == original.text
    assert result.runtime_version == "omlx test replay"
    assert prompt_hash == "sf1"
    with pytest.raises(FileNotFoundError):
        call("SELECT 2", "sf10")
    generate.assert_called_once()


def test_replay_endpoints_are_offline(tmp_path, monkeypatch):
    cfg = replace(service.settings, enable_llm=True, model_provider="omlx")
    monkeypatch.setattr(service, "settings", cfg)
    monkeypatch.setattr("app.llm.generator.settings", cfg)
    monkeypatch.setenv("OMLX_MODE", "replay")
    monkeypatch.setenv("OMLX_RECORD_DIR", str(tmp_path))
    request = GenerateCandidatesRequest(
        request_id="r", invocation_id="i", template_fingerprint="t", normalized_sql="SELECT 1",
        config=GenerationConfig(model="m", enable_rules=False),
    )
    with (
        patch("app.main.connect_target"),
        patch("app.main.model_client") as metadata,
        patch("app.llm.generator.model_client") as generate,
    ):
        assert service.models() == {"models": []}
        assert service.health()["provider_connected"] is False
        with pytest.raises(FileNotFoundError):
            service.generate_candidates(request)
        request.config.model_provider = "ollama"
        with pytest.raises(ValueError, match="switch providers"):
            service.generate_candidates(request)
    metadata.assert_not_called()
    generate.assert_not_called()
    assert not list(tmp_path.iterdir())


def test_omlx_failure_cannot_be_scored_as_no_candidate(monkeypatch):
    monkeypatch.setenv("OMLX_MODE", "live")
    request = GenerateCandidatesRequest(
        request_id="r", invocation_id="i", template_fingerprint="t", normalized_sql="SELECT 1",
        config=GenerationConfig(model="m", model_provider="omlx"),
    )
    client = Mock()
    client.generate.side_effect = httpx.ReadTimeout("timeout")
    with pytest.raises(httpx.ReadTimeout):
        apply_llm_candidates(request, ollama_url="", client=client)
    request.config.model_name = ""
    with pytest.raises(ValueError, match="Missing oMLX model"):
        apply_llm_candidates(request, ollama_url="", client=client)
    client.generate.assert_called_once()


@pytest.mark.parametrize("answer", ["NO_OPTIMIZATION", "not a SQL statement"])
def test_capture_status_records_persistence_independently_of_sql_intake(
    tmp_path, monkeypatch, answer
):
    monkeypatch.setenv("OMLX_RECORD_DIR", str(tmp_path))
    request = GenerateCandidatesRequest(
        request_id="r", invocation_id="i", template_fingerprint="t", normalized_sql="SELECT 1",
        config=GenerationConfig(model="alias", model_provider="omlx"),
    )
    client = Mock()
    client.generate.return_value = ModelResponse(answer, "canonical", None, "test")
    for mode in ("live", "capture", "resume", "replay"):
        monkeypatch.setenv("OMLX_MODE", mode)
        result = apply_llm_candidates(request, ollama_url="", client=client)
        assert not result.candidates
        assert result.runtime.requested_name == "alias"
        assert result.runtime.name == "canonical"
        assert result.runtime.capture_recorded == (mode in {"capture", "resume"})
        assert bool(list(tmp_path.glob("*.json"))) == (mode != "live")
    assert client.generate.call_count == 2
