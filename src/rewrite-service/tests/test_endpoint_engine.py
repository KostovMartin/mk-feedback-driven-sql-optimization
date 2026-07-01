"""The /validate-equivalence endpoint must forward the configured target engine.

Regression guard: the endpoint previously called validate_equivalence() without the engine
argument, so it defaulted to "postgres" and handed a DuckDB connection string to psycopg
(500). The direct-call unit tests in test_equivalence_duckdb.py did not cover the endpoint
wiring, so this asserts the endpoint passes settings.target_engine through.
"""
from __future__ import annotations

import dataclasses

import app.main as main


def test_validate_equivalence_endpoint_forwards_target_engine(monkeypatch):
    captured: dict[str, object] = {}

    def fake_validate_equivalence(connection_string, request, engine="postgres"):
        captured["connection_string"] = connection_string
        captured["engine"] = engine
        return "sentinel-response"

    monkeypatch.setattr(main, "validate_equivalence", fake_validate_equivalence)
    # Settings is a frozen dataclass, so swap the whole object the endpoint reads.
    monkeypatch.setattr(
        main,
        "settings",
        dataclasses.replace(
            main.settings, target_engine="duckdb", target_db_connection="/data/tpch.duckdb"
        ),
    )

    result = main.validate_equivalence_endpoint(request=object())

    assert result == "sentinel-response"
    assert captured["engine"] == "duckdb"
    assert captured["connection_string"] == "/data/tpch.duckdb"
