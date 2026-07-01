from app.engine import (
    DuckDbDialect,
    PostgresDialect,
    connect_target,
    dialect_for,
    supports_adversarial_gate,
)


def test_duckdb_in_memory_roundtrip():
    conn = connect_target(":memory:", "duckdb")
    d = dialect_for("duckdb")
    assert isinstance(d, DuckDbDialect)
    with conn.cursor() as cur:
        cur.execute("CREATE TABLE t(id INTEGER, name VARCHAR)")
        cur.execute("INSERT INTO t VALUES (1, 'a'), (2, 'b')")
        sql, params = d.bind("SELECT name FROM t WHERE id = $1", [("$1", "integer", 2)])
        cur.execute(sql, params)
        assert cur.fetchall() == [("b",)]
        assert [c.name for c in d.describe(cur)] == ["name"]
    conn.close()


def test_capabilities_and_dialect_selection():
    assert supports_adversarial_gate("postgres") is True
    assert supports_adversarial_gate("duckdb") is False
    assert isinstance(dialect_for("postgres"), PostgresDialect)
    assert isinstance(dialect_for("duckdb"), DuckDbDialect)


def test_postgres_bind_converts_dollar_to_percent_s():
    sql, values = PostgresDialect().bind(
        "SELECT * FROM t WHERE a = $1 AND b = $2 AND c = $1",
        [("$1", "integer", 5), ("$2", "text", "x")],
    )
    assert sql == "SELECT * FROM t WHERE a = %s AND b = %s AND c = %s"
    assert values == [5, "x", 5]


def test_duckdb_bind_keeps_dollar_and_orders_values():
    sql, values = DuckDbDialect().bind(
        "SELECT * FROM t WHERE a = $1 AND b = $2 AND c = $1",
        [("$2", "text", "x"), ("$1", "integer", 5)],
    )
    assert sql == "SELECT * FROM t WHERE a = $1 AND b = $2 AND c = $1"
    assert values == [5, "x"]
