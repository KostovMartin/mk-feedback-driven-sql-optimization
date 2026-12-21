"""Store the final answer once and run it through the ordinary gates at another scale."""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Callable
from dataclasses import asdict, replace
from pathlib import Path

from app.llm.client import ModelResponse


def recorded_response(
    *,
    model: str,
    sql: str,
    temperature: float,
    version: str,
    prompt_hash: str,
    generate: Callable[[], ModelResponse],
) -> tuple[ModelResponse, str]:
    mode = os.environ.get("OMLX_MODE", "live")
    if mode == "live":
        return generate(), prompt_hash
    if mode not in {"capture", "resume", "replay"}:
        raise ValueError("Invalid OMLX_MODE")
    # Row counts and planner context change with scale. Match the SQL and fixed
    # inference settings, and retain the original prompt hash for attribution.
    identity = {
        "model": model,
        "sql": sql,
        "temperature": temperature,
        "version": version,
        "max_tokens": int(os.environ.get("OMLX_MAX_TOKENS", "8192")),
        "enable_thinking": False,
    }
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    record_dir = os.environ.get("OMLX_RECORD_DIR", "")
    if not record_dir.strip():
        raise ValueError("OMLX_RECORD_DIR is required for capture, resume and replay")
    path = Path(record_dir) / f"{key}.json"
    if mode == "replay" or (mode == "resume" and path.exists()):
        saved = json.loads(path.read_text(encoding="utf-8"))
        if saved["identity"] != identity:
            raise ValueError("Incompatible generation record")
        response = ModelResponse(**saved["response"])
        original_hash = saved["prompt_hash"]
        if not isinstance(original_hash, str) or not original_hash.strip():
            raise ValueError("Missing recorded prompt hash")
        if not response.text.strip() or not response.model_name.strip():
            raise ValueError("Incomplete generation record")
        replay = replace(response, runtime_version=f"{response.runtime_version} replay")
        return replay, original_hash
    if path.exists():
        raise FileExistsError("Use a fresh capture directory or replay existing responses")
    response = generate()
    temporary = path.with_suffix(".partial")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(
            {"identity": identity, "prompt_hash": prompt_hash, "response": asdict(response)},
            file,
        )
    temporary.replace(path)
    return response, prompt_hash
