import duckdb

from app.api.models import (
    EquivalenceConfig,
    EquivalenceRequest,
    ParameterSet,
    ParameterValue,
)
from app.validation.equivalence import validate_equivalence


def _request(original: str, candidate: str) -> EquivalenceRequest:
    return EquivalenceRequest(
        request_id="r",
        candidate_id="c",
        original_sql=original,
        candidate_sql=candidate,
        parameter_sets=[
            ParameterSet(
                parameter_set_id="p",
                parameters=[ParameterValue(position="$1", type="integer", value=1)],
            )
        ],
        config=EquivalenceConfig(),
    )


def _make_db(tmp_path) -> str:
    db = str(tmp_path / "t.duckdb")
    con = duckdb.connect(db)
    con.execute("CREATE TABLE li(id INTEGER, v INTEGER)")
    con.execute("INSERT INTO li VALUES (1, 10), (2, 20), (3, 30)")
    con.close()
    return db


def test_duckdb_equivalent_pair_passes(tmp_path):
    db = _make_db(tmp_path)
    resp = validate_equivalence(
        db,
        _request(
            "SELECT id, v FROM li WHERE id >= $1",
            "SELECT id, v FROM li WHERE id >= $1 ORDER BY id",
        ),
        engine="duckdb",
    )
    assert resp.passed is True
    assert resp.method_used == "full_comparison"
    assert resp.adversarial_result is None


def test_duckdb_non_equivalent_pair_fails(tmp_path):
    db = _make_db(tmp_path)
    resp = validate_equivalence(
        db,
        _request(
            "SELECT id, v FROM li WHERE id >= $1",
            "SELECT id, v FROM li WHERE id > $1",  # drops the boundary row
        ),
        engine="duckdb",
    )
    assert resp.passed is False
