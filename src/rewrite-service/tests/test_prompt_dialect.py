from app.llm.prompt_builder import SYSTEM_PROMPT, build_single_candidate_prompt


def _build(dialect=None):
    kwargs = dict(normalized_sql="SELECT 1", schema_context={}, baseline_plan={})
    if dialect is not None:
        kwargs["dialect"] = dialect
    return build_single_candidate_prompt(**kwargs)


def test_default_dialect_is_postgres_byte_identical():
    bundle = _build()
    assert bundle.system_prompt == SYSTEM_PROMPT
    assert "PostgreSQL" in bundle.system_prompt
    assert "Optimize this PostgreSQL SELECT query" in bundle.user_prompt


def test_duckdb_dialect_tags_prompts_and_changes_hash():
    pg = _build("PostgreSQL")
    duck = _build("DuckDB")
    assert "You are a DuckDB query optimization expert." in duck.system_prompt
    assert "PostgreSQL" not in duck.system_prompt
    assert "Optimize this DuckDB SELECT query" in duck.user_prompt
    assert duck.prompt_hash != pg.prompt_hash
