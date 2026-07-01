import importlib


def test_target_engine_defaults_to_postgres(monkeypatch):
    monkeypatch.delenv("TARGET_ENGINE", raising=False)
    import app.config as c
    importlib.reload(c)
    assert c.settings.target_engine == "postgres"


def test_target_engine_reads_env(monkeypatch):
    monkeypatch.setenv("TARGET_ENGINE", "DuckDB")
    import app.config as c
    importlib.reload(c)
    assert c.settings.target_engine == "duckdb"
