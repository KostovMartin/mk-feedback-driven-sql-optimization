from app.validation.instance_generator import generate_instances
from app.validation.schema_slice import build_schema_slice

CTX = {"snapshot_hash": "x", "tables": [
    {"schema": "public", "name": "parent", "row_estimate": 0,
     "columns": [{"name": "pid", "type": "integer", "nullable": False, "ordinal_position": 1}],
     "indexes": [], "constraints": [
        {"name": "parent_pk", "type": "primary_key", "columns": ["pid"],
         "referenced_table": None, "referenced_columns": []}]},
    {"schema": "public", "name": "child", "row_estimate": 0,
     "columns": [
        {"name": "cid", "type": "integer", "nullable": False, "ordinal_position": 1},
        {"name": "pid", "type": "integer", "nullable": False, "ordinal_position": 2},
        {"name": "label", "type": "text", "nullable": True, "ordinal_position": 3}],
     "indexes": [], "constraints": [
        {"name": "child_pk", "type": "primary_key", "columns": ["cid"],
         "referenced_table": None, "referenced_columns": []},
        {"name": "child_fk", "type": "foreign_key", "columns": ["pid"],
         "referenced_table": "parent", "referenced_columns": ["pid"]}]}]}


def _slice():
    return build_schema_slice(CTX, referenced_tables=["child"])


def test_deterministic_by_seed() -> None:
    a = generate_instances(_slice(), seed=7, budget=12)
    b = generate_instances(_slice(), seed=7, budget=12)
    assert a == b


def test_includes_empty_and_nonempty_instances() -> None:
    instances = generate_instances(_slice(), seed=7, budget=12)
    assert any(all(len(rows) == 0 for rows in inst.values()) for inst in instances)
    assert any(any(len(rows) > 0 for rows in inst.values()) for inst in instances)


def test_primary_key_unique_within_table() -> None:
    for inst in generate_instances(_slice(), seed=7, budget=12):
        for rows in inst.values():
            keys = [r["cid"] for r in rows if "cid" in r]
            assert len(keys) == len(set(keys))


def test_child_fk_values_reference_existing_parent() -> None:
    for inst in generate_instances(_slice(), seed=7, budget=12):
        parent_ids = {r["pid"] for r in inst.get("parent", [])}
        for r in inst.get("child", []):
            assert r["pid"] in parent_ids


def test_not_null_columns_never_null() -> None:
    for inst in generate_instances(_slice(), seed=7, budget=12):
        for r in inst.get("child", []):
            assert r["cid"] is not None and r["pid"] is not None


def test_some_instance_has_null_in_nullable_column() -> None:
    instances = generate_instances(_slice(), seed=7, budget=12)
    assert any(any(r.get("label") is None for r in inst.get("child", [])) for inst in instances)


def test_some_instance_has_duplicate_nonkey_rows() -> None:
    instances = generate_instances(_slice(), seed=7, budget=12)
    def has_dup(inst):
        rows = inst.get("child", [])
        labels = [r.get("label") for r in rows]
        return len(labels) >= 2 and len(set(labels)) < len(labels)
    assert any(has_dup(inst) for inst in instances)
