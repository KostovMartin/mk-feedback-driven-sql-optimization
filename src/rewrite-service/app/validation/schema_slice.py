from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class UnsupportedSchema(Exception):
    """Raised when a referenced table or column type cannot be modelled as a temp table."""


@dataclass(frozen=True)
class ForeignKey:
    columns: list[str]
    referenced_table: str
    referenced_columns: list[str]


@dataclass(frozen=True)
class SliceColumn:
    name: str
    type: str
    nullable: bool
    ordinal_position: int


@dataclass(frozen=True)
class SliceTable:
    name: str
    columns: list[SliceColumn]
    primary_key: list[str]
    unique: list[list[str]]
    not_null: set[str]
    foreign_keys: list[ForeignKey]


@dataclass(frozen=True)
class SchemaSlice:
    tables: dict[str, SliceTable] = field(default_factory=dict)

    def creation_order(self) -> list[str]:
        ordered: list[str] = []
        visiting: set[str] = set()

        def visit(name: str) -> None:
            if name in ordered:
                return
            if name in visiting:
                return
            visiting.add(name)
            for fk in self.tables[name].foreign_keys:
                if fk.referenced_table in self.tables and fk.referenced_table != name:
                    visit(fk.referenced_table)
            visiting.discard(name)
            ordered.append(name)

        for name in sorted(self.tables):
            visit(name)
        return ordered


_SAFE_TYPE_PREFIXES = (
    "integer", "int", "bigint", "smallint", "serial", "bigserial",
    "numeric", "decimal", "real", "double precision",
    "character varying", "varchar", "character", "char", "text",
    "date", "timestamp", "boolean", "bool",
)


_MISSING = object()


def _field(mapping: dict[str, Any], *names: str, default: Any = _MISSING) -> Any:
    """Read the first present key out of several casings. The .NET runner serializes
    schema_context with JsonSerializerDefaults.Web (camelCase: ordinalPosition,
    referencedTable, referencedColumns), while fixtures and earlier consumers use
    snake_case. Accept both so the gate works against the real wire payload."""
    for name in names:
        if name in mapping:
            return mapping[name]
    if default is not _MISSING:
        return default
    raise KeyError(names[0])


def _normalize_table_name(raw: str) -> str:
    return raw.split(".")[-1].strip().strip('"').lower()


def _is_safe_type(type_name: str) -> bool:
    lowered = type_name.strip().lower()
    return any(lowered.startswith(prefix) for prefix in _SAFE_TYPE_PREFIXES)


def build_schema_slice(
    schema_context: dict[str, Any], referenced_tables: list[str]
) -> SchemaSlice:
    by_name: dict[str, dict[str, Any]] = {
        _normalize_table_name(table["name"]): table
        for table in schema_context.get("tables", [])
    }
    wanted = {_normalize_table_name(name) for name in referenced_tables}
    missing = sorted(name for name in wanted if name not in by_name)
    if missing:
        raise UnsupportedSchema(f"referenced tables not in schema_context: {missing}")

    closure: set[str] = set()
    frontier = set(wanted)
    while frontier:
        name = frontier.pop()
        if name in closure or name not in by_name:
            continue
        closure.add(name)
        for con in by_name[name].get("constraints", []):
            ref_name = _field(con, "referenced_table", "referencedTable", default=None)
            if con.get("type") == "foreign_key" and ref_name:
                ref = _normalize_table_name(ref_name)
                if ref in by_name and ref not in closure:
                    frontier.add(ref)

    tables: dict[str, SliceTable] = {}
    for name in closure:
        raw = by_name[name]
        columns = [
            SliceColumn(
                c["name"], c["type"], bool(c["nullable"]),
                int(_field(c, "ordinal_position", "ordinalPosition")),
            )
            for c in sorted(
                raw.get("columns", []),
                key=lambda c: _field(c, "ordinal_position", "ordinalPosition", default=0),
            )
        ]
        pk: list[str] = []
        unique: list[list[str]] = []
        fks: list[ForeignKey] = []
        for con in raw.get("constraints", []):
            ctype = con.get("type")
            cols = list(con.get("columns", []))
            if ctype == "primary_key":
                pk = cols
            elif ctype == "unique":
                unique.append(cols)
            else:
                ref_name = _field(con, "referenced_table", "referencedTable", default=None)
                if ctype == "foreign_key" and ref_name:
                    ref = _normalize_table_name(ref_name)
                    if ref in closure:
                        ref_cols = _field(
                            con, "referenced_columns", "referencedColumns", default=[])
                        fks.append(ForeignKey(cols, ref, list(ref_cols)))
        not_null = {c.name for c in columns if not c.nullable}
        tables[name] = SliceTable(name, columns, pk, unique, not_null, fks)
    return SchemaSlice(tables=tables)


def render_temp_ddl(slice_: SchemaSlice) -> list[str]:
    statements: list[str] = []
    for name in slice_.creation_order():
        table = slice_.tables[name]
        lines: list[str] = []
        for col in table.columns:
            if not _is_safe_type(col.type):
                raise UnsupportedSchema(
                    f"unsupported column type {col.type!r} on {name}.{col.name}"
                )
            null_clause = "" if col.nullable else " NOT NULL"
            lines.append(f"{col.name} {col.type}{null_clause}")
        if table.primary_key:
            lines.append(f"PRIMARY KEY ({', '.join(table.primary_key)})")
        for uq in table.unique:
            lines.append(f"UNIQUE ({', '.join(uq)})")
        for fk in table.foreign_keys:
            lines.append(
                f"FOREIGN KEY ({', '.join(fk.columns)}) "
                f"REFERENCES {fk.referenced_table} ({', '.join(fk.referenced_columns)})"
            )
        body = ",\n  ".join(lines)
        statements.append(f"CREATE TEMP TABLE {name} (\n  {body}\n) ON COMMIT DROP")
    return statements
