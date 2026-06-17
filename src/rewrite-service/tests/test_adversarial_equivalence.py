import os

import psycopg
import pytest

from app.validation.adversarial_equivalence import run_adversarial_gate
from app.validation.schema_slice import build_schema_slice

DSN = os.environ.get(
    "GATE_TEST_DSN",
    "host=localhost port=5432 dbname=tpch user=postgres password=postgres",
)

LINEITEM_CTX = {"snapshot_hash": "x", "tables": [
    {"schema": "public", "name": "li", "row_estimate": 0,
     "columns": [
        {"name": "k", "type": "integer", "nullable": False, "ordinal_position": 1},
        {"name": "mode", "type": "text", "nullable": True, "ordinal_position": 2},
        {"name": "price", "type": "numeric", "nullable": True, "ordinal_position": 3}],
     "indexes": [], "constraints": [
        {"name": "li_pk", "type": "primary_key", "columns": ["k"],
         "referenced_table": None, "referenced_columns": []}]}]}


@pytest.fixture(scope="module")
def connection():
    try:
        conn = psycopg.connect(DSN, autocommit=False, connect_timeout=3)
    except Exception:
        pytest.skip("no Postgres available for adversarial-gate integration test")
    yield conn
    conn.close()


def _slice():
    return build_schema_slice(LINEITEM_CTX, referenced_tables=["li"])


def test_distinct_removal_is_proven_neq(connection) -> None:
    decision = run_adversarial_gate(
        connection,
        original_sql="SELECT DISTINCT mode FROM li",
        candidate_sql="SELECT mode FROM li",
        parameter_signature=[],
        schema_slice=_slice(),
        instance_budget=12,
        seed=7,
    )
    assert decision.status == "PROVEN_NEQ"
    assert decision.witness is not None


def test_truly_equivalent_pair_is_empirical_eq(connection) -> None:
    decision = run_adversarial_gate(
        connection,
        original_sql="SELECT k, price FROM li WHERE k > $1::integer",
        candidate_sql="SELECT k, price FROM li WHERE $1::integer < k",
        parameter_signature=[{"position": "$1", "type": "integer"}],
        schema_slice=_slice(),
        instance_budget=12,
        seed=7,
    )
    assert decision.status == "EMPIRICAL_EQ"
    assert decision.witness is None


def test_connection_left_clean(connection) -> None:
    run_adversarial_gate(
        connection,
        original_sql="SELECT mode FROM li",
        candidate_sql="SELECT mode FROM li",
        parameter_signature=[],
        schema_slice=_slice(),
        instance_budget=4,
        seed=1,
    )
    with connection.cursor() as cur:
        cur.execute("SELECT to_regclass('pg_temp.li')")
        assert cur.fetchone()[0] is None
    connection.rollback()


# --- Regression corpus (spec section 6): soundness demonstrations ---


def test_not_in_nullable_vs_not_exists_is_proven_neq(connection) -> None:
    # NOT IN over a nullable column is not equivalent to a NOT EXISTS anti-join when the
    # subquery can yield NULL: a NULL-in-nullable instance is the witness.
    decision = run_adversarial_gate(
        connection,
        original_sql=(
            "SELECT k FROM li WHERE price NOT IN "
            "(SELECT price FROM li WHERE mode = $1::text)"
        ),
        candidate_sql=(
            "SELECT k FROM li WHERE NOT EXISTS "
            "(SELECT 1 FROM li li2 WHERE li2.mode = $1::text AND li2.price = li.price)"
        ),
        parameter_signature=[{"position": "$1", "type": "text"}],
        schema_slice=_slice(),
        instance_budget=16,
        seed=7,
    )
    assert decision.status == "PROVEN_NEQ"
    assert decision.witness is not None


def test_alias_only_projection_rename_is_empirical_eq(connection) -> None:
    decision = run_adversarial_gate(
        connection,
        original_sql="SELECT mode AS m FROM li",
        candidate_sql="SELECT mode AS m FROM li",
        parameter_signature=[],
        schema_slice=_slice(),
        instance_budget=12,
        seed=7,
    )
    assert decision.status == "EMPIRICAL_EQ"
    assert decision.witness is None
