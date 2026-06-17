from __future__ import annotations

import random
from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from app.validation.schema_slice import SchemaSlice, SliceColumn, SliceTable

Instance = dict[str, list[dict[str, Any]]]


def _base_value(column: SliceColumn, rng: random.Random, salt: int) -> Any:
    t = column.type.lower()
    if t.startswith(("integer", "int", "bigint", "smallint", "serial", "bigserial")):
        return salt
    if t.startswith(("numeric", "decimal", "real", "double")):
        return Decimal(salt)
    if t.startswith(("character varying", "varchar", "character", "char", "text")):
        return f"v{salt}"
    if t.startswith("date"):
        return date(1995, 1, 1) + timedelta(days=salt)
    if t.startswith("timestamp"):
        return date(1995, 1, 1) + timedelta(days=salt)
    if t.startswith(("boolean", "bool")):
        return bool(salt % 2)
    return f"v{salt}"


def _boundary_value(column: SliceColumn) -> Any:
    t = column.type.lower()
    if t.startswith(("integer", "int", "bigint", "smallint", "serial", "bigserial")):
        return 0
    if t.startswith(("numeric", "decimal", "real", "double")):
        return Decimal(0)
    if t.startswith(("character varying", "varchar", "character", "char", "text")):
        return ""
    if t.startswith("date"):
        return date(1992, 1, 1)
    if t.startswith(("boolean", "bool")):
        return False
    return ""


def _row(table: SliceTable, rng: random.Random, key: int, *, nullify_nullable: bool,
         boundary: bool, fk_parent_keys: dict[str, list[Any]],
         null_columns: set[str] | None = None) -> dict[str, Any]:
    fk_by_col: dict[str, tuple[str, str]] = {}
    for fk in table.foreign_keys:
        for fk_col, ref_col in zip(fk.columns, fk.referenced_columns, strict=False):
            fk_by_col[fk_col] = (fk.referenced_table, ref_col)
    pk = set(table.primary_key)
    row: dict[str, Any] = {}
    for col in table.columns:
        if col.name in fk_by_col:
            ref_table, _ = fk_by_col[col.name]
            choices = fk_parent_keys.get(ref_table) or [key]
            row[col.name] = rng.choice(choices)
        elif col.name in pk:
            row[col.name] = key
        elif col.nullable and null_columns is not None:
            # Selective NULL: only the designated columns are nulled this row; the rest get
            # base values. This exposes per-column NULL-semantics bugs (e.g. NOT IN over a
            # nullable column) that nulling every nullable column at once would hide.
            row[col.name] = None if col.name in null_columns else _base_value(col, rng, key)
        elif col.nullable and nullify_nullable:
            row[col.name] = None
        elif boundary:
            row[col.name] = _boundary_value(col)
        else:
            row[col.name] = _base_value(col, rng, key)
    return row


def _nullable_target_columns(table: SliceTable) -> list[str]:
    pk = set(table.primary_key)
    fk_cols = {c for fk in table.foreign_keys for c in fk.columns}
    return [
        c.name
        for c in table.columns
        if c.nullable and c.name not in pk and c.name not in fk_cols
    ]


def _instance(slice_: SchemaSlice, rng: random.Random, *, rows_per_table: int,
              nullify_nullable: bool, boundary: bool, duplicate: bool,
              null_only_column: str | None = None) -> Instance:
    instance: Instance = {}
    parent_keys: dict[str, list[Any]] = {}
    for name in slice_.creation_order():
        table = slice_.tables[name]
        targets = _nullable_target_columns(table)
        # Null exactly one column in every row (base values elsewhere) so a row exists with a
        # real value in the other nullable columns and NULL here. This exposes per-column
        # NULL-semantics bugs (e.g. NOT IN over a nullable column) that whole-row nulling hides.
        null_columns = ({null_only_column} if null_only_column in targets else None)
        rows: list[dict[str, Any]] = []
        for i in range(rows_per_table):
            rows.append(_row(table, rng, key=i + 1, nullify_nullable=nullify_nullable,
                             boundary=boundary, fk_parent_keys=parent_keys,
                             null_columns=null_columns))
        if duplicate and rows_per_table >= 1 and table.columns:
            dup = dict(rows[0])
            for col in table.columns:
                if col.name in set(table.primary_key):
                    dup[col.name] = rows_per_table + 1
            rows.append(dup)
        instance[name] = rows
        if table.primary_key:
            pk_col = table.primary_key[0]
            parent_keys[name] = [r[pk_col] for r in rows]
    return instance


def generate_instances(slice_: SchemaSlice, seed: int, budget: int) -> list[Instance]:
    rng = random.Random(seed)
    specs: list[dict[str, Any]] = [
        dict(rows_per_table=0, nullify_nullable=False, boundary=False, duplicate=False),
        dict(rows_per_table=1, nullify_nullable=False, boundary=False, duplicate=False),
        dict(rows_per_table=2, nullify_nullable=False, boundary=False, duplicate=True),
        dict(rows_per_table=2, nullify_nullable=True, boundary=False, duplicate=False),
        dict(rows_per_table=2, nullify_nullable=False, boundary=True, duplicate=False),
        dict(rows_per_table=3, nullify_nullable=True, boundary=False, duplicate=True),
    ]
    instances = [_instance(slice_, rng, **spec) for spec in specs]
    # One selective-NULL instance per distinct nullable column: that column is NULL in every
    # row while the others keep base values. Exposes per-column NULL-semantics bugs (e.g.
    # NOT IN over a nullable column) that nulling every nullable column at once would hide.
    null_only_columns: list[str] = []
    for table in slice_.tables.values():
        for column in _nullable_target_columns(table):
            if column not in null_only_columns:
                null_only_columns.append(column)
    for column in sorted(null_only_columns):
        instances.append(_instance(slice_, rng, rows_per_table=2, nullify_nullable=False,
                                   boundary=False, duplicate=False, null_only_column=column))
    i = 0
    while len(instances) < budget:
        instances.append(_instance(slice_, rng, rows_per_table=2 + (i % 3),
                                   nullify_nullable=bool(i % 2), boundary=False,
                                   duplicate=bool(i % 2)))
        i += 1
    return instances[:budget]
