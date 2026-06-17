from app.validation.formal_fragment import classify_fragment

SCHEMA = {"snapshot_hash": "x", "tables": [
    {"schema": "public", "name": "lineitem", "row_estimate": 0,
     "columns": [{"name": "l_quantity", "type": "numeric", "nullable": True, "ordinal_position": 1},
                 {"name": "l_shipmode", "type": "text", "nullable": True, "ordinal_position": 2}],
     "indexes": [], "constraints": []}]}


def _supported(orig: str, cand: str) -> bool:
    return classify_fragment(orig, cand, SCHEMA).supported


def test_simple_select_pair_supported() -> None:
    assert _supported(
        "SELECT l_quantity FROM lineitem WHERE l_shipmode = $1::text",
        "SELECT l_quantity FROM lineitem WHERE l_shipmode = $1::text",
    )


def test_volatile_function_unsupported() -> None:
    decision = classify_fragment(
        "SELECT now() FROM lineitem", "SELECT now() FROM lineitem", SCHEMA
    )
    assert not decision.supported
    assert any("volatile" in r for r in decision.reasons)


def test_window_function_unsupported() -> None:
    decision = classify_fragment(
        "SELECT sum(l_quantity) OVER () FROM lineitem",
        "SELECT sum(l_quantity) OVER () FROM lineitem",
        SCHEMA,
    )
    assert not decision.supported
    assert any("window" in r for r in decision.reasons)


def test_limit_without_order_unsupported() -> None:
    decision = classify_fragment(
        "SELECT l_quantity FROM lineitem LIMIT 10",
        "SELECT l_quantity FROM lineitem LIMIT 10",
        SCHEMA,
    )
    assert not decision.supported
    assert any("limit" in r.lower() for r in decision.reasons)


def test_qualified_table_name_unsupported() -> None:
    decision = classify_fragment(
        "SELECT l_quantity FROM public.lineitem",
        "SELECT l_quantity FROM public.lineitem",
        SCHEMA,
    )
    assert not decision.supported
    assert any("qualified" in r.lower() for r in decision.reasons)


def test_non_select_unsupported() -> None:
    assert not _supported("UPDATE lineitem SET l_quantity = 1", "SELECT 1 FROM lineitem")


def test_recursive_cte_unsupported() -> None:
    sql = (
        "WITH RECURSIVE t AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM t WHERE n < 5) "
        "SELECT n FROM t"
    )
    decision = classify_fragment(sql, sql, SCHEMA)
    assert not decision.supported
    assert any("recursive" in r.lower() for r in decision.reasons)
