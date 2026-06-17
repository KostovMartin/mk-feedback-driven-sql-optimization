from app.validation.schema_slice import (
    UnsupportedSchema,
    build_schema_slice,
    render_temp_ddl,
)

SCHEMA_CONTEXT = {
    "snapshot_hash": "abc",
    "tables": [
        {
            "schema": "public",
            "name": "customer",
            "row_estimate": 1000,
            "columns": [
                {"name": "c_custkey", "type": "integer", "nullable": False, "ordinal_position": 1},
                {
                    "name": "c_name", "type": "character varying(25)",
                    "nullable": True, "ordinal_position": 2,
                },
            ],
            "indexes": [],
            "constraints": [
                {"name": "customer_pkey", "type": "primary_key", "columns": ["c_custkey"],
                 "referenced_table": None, "referenced_columns": []},
            ],
        },
        {
            "schema": "public",
            "name": "orders",
            "row_estimate": 5000,
            "columns": [
                {"name": "o_orderkey", "type": "integer", "nullable": False, "ordinal_position": 1},
                {"name": "o_custkey", "type": "integer", "nullable": False, "ordinal_position": 2},
                {"name": "o_total", "type": "numeric(12,2)", "nullable": True, "ordinal_position": 3},  # noqa: E501
            ],
            "indexes": [],
            "constraints": [
                {"name": "orders_pkey", "type": "primary_key", "columns": ["o_orderkey"],
                 "referenced_table": None, "referenced_columns": []},
                {"name": "orders_cust_fk", "type": "foreign_key", "columns": ["o_custkey"],
                 "referenced_table": "customer", "referenced_columns": ["c_custkey"]},
            ],
        },
    ],
}


def test_build_slice_keeps_only_referenced_tables() -> None:
    slice_ = build_schema_slice(SCHEMA_CONTEXT, referenced_tables=["orders"])
    assert set(slice_.tables) == {"orders", "customer"}  # FK target pulled in
    assert slice_.tables["orders"].primary_key == ["o_orderkey"]
    assert slice_.tables["orders"].not_null == {"o_orderkey", "o_custkey"}
    fk = slice_.tables["orders"].foreign_keys[0]
    assert fk.columns == ["o_custkey"] and fk.referenced_table == "customer"


def test_creation_order_parents_before_children() -> None:
    slice_ = build_schema_slice(SCHEMA_CONTEXT, referenced_tables=["orders"])
    assert slice_.creation_order().index("customer") < slice_.creation_order().index("orders")


def test_missing_table_raises_unsupported() -> None:
    try:
        build_schema_slice(SCHEMA_CONTEXT, referenced_tables=["nonexistent"])
    except UnsupportedSchema as exc:
        assert "nonexistent" in str(exc)
    else:
        raise AssertionError("expected UnsupportedSchema")


def test_render_temp_ddl_emits_constraints_and_safe_types() -> None:
    slice_ = build_schema_slice(SCHEMA_CONTEXT, referenced_tables=["orders"])
    ddl = render_temp_ddl(slice_)
    customer_idx = next(i for i, s in enumerate(ddl) if "TEMP TABLE customer" in s)
    orders_idx = next(i for i, s in enumerate(ddl) if "TEMP TABLE orders" in s)
    assert customer_idx < orders_idx
    orders_ddl = ddl[orders_idx]
    assert "o_orderkey integer NOT NULL" in orders_ddl
    assert "PRIMARY KEY (o_orderkey)" in orders_ddl
    assert "REFERENCES customer (c_custkey)" in orders_ddl
    assert "ON COMMIT DROP" in orders_ddl


def test_build_slice_accepts_camelcase_wire_payload() -> None:
    # The .NET runner serializes schema_context with JsonSerializerDefaults.Web, so the
    # real payload uses camelCase (ordinalPosition, referencedTable, referencedColumns).
    # build_schema_slice must parse it; a snake_case-only reader raised KeyError -> HTTP 500.
    ctx = {
        "snapshotHash": "abc",
        "tables": [
            {"schema": "public", "name": "customer", "rowEstimate": 10,
             "columns": [{"name": "c_custkey", "type": "integer", "nullable": False,
                          "ordinalPosition": 1}],
             "indexes": [],
             "constraints": [{"name": "customer_pkey", "type": "primary_key",
                              "columns": ["c_custkey"], "referencedTable": None,
                              "referencedColumns": []}]},
            {"schema": "public", "name": "orders", "rowEstimate": 50,
             "columns": [
                 {"name": "o_orderkey", "type": "integer", "nullable": False,
                  "ordinalPosition": 1},
                 {"name": "o_custkey", "type": "integer", "nullable": False,
                  "ordinalPosition": 2}],
             "indexes": [],
             "constraints": [{"name": "orders_cust_fk", "type": "foreign_key",
                              "columns": ["o_custkey"], "referencedTable": "customer",
                              "referencedColumns": ["c_custkey"]}]},
        ],
    }
    slice_ = build_schema_slice(ctx, referenced_tables=["orders"])
    assert set(slice_.tables) == {"orders", "customer"}  # camelCase FK target pulled in
    assert [c.name for c in slice_.tables["orders"].columns] == ["o_orderkey", "o_custkey"]
    fk = slice_.tables["orders"].foreign_keys[0]
    assert fk.referenced_table == "customer" and fk.referenced_columns == ["c_custkey"]


def test_unsupported_type_raises() -> None:
    ctx = {"snapshot_hash": "x", "tables": [{
        "schema": "public", "name": "t", "row_estimate": 0,
        "columns": [{"name": "g", "type": "geometry", "nullable": True, "ordinal_position": 1}],
        "indexes": [], "constraints": []}]}
    try:
        render_temp_ddl(build_schema_slice(ctx, referenced_tables=["t"]))
    except UnsupportedSchema as exc:
        assert "geometry" in str(exc)
    else:
        raise AssertionError("expected UnsupportedSchema")
