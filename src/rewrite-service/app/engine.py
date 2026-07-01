"""Target-engine seam for the rewrite service.

The service optimizes a *target* database. PostgreSQL is the default; DuckDB is a second,
embedded target opened read-only from a file. Everything engine-specific about *executing* a
query against the target lives here, behind a small `Dialect` and a `connect_target` factory:

  - connection creation (psycopg vs embedded duckdb, read-only),
  - parameter binding ($N canonical -> psycopg %s, or native duckdb $N positional),
  - per-statement timeout (Postgres SET LOCAL; DuckDB has none -> no-op),
  - read-only snapshot transaction (Postgres BEGIN ... REPEATABLE READ; DuckDB n/a),
  - cursor `description` -> ColumnShape (psycopg Column attrs vs DBAPI tuples).

The adversarial equivalence gate is PostgreSQL-only (temp-table shadowing + savepoints);
`supports_adversarial_gate` reports the capability so callers degrade to UNSUPPORTED on duckdb.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any, Protocol

TargetEngine = str  # "postgres" | "duckdb"

_PARAMETER_RE = re.compile(r"\$(\d+)")


@dataclass(frozen=True)
class ColumnShape:
    name: str
    type_code: str


def _coerce(type_name: str, value: Any) -> Any:
    """Engine-neutral value coercion from the parameter's declared type (kept identical to the
    historical equivalence._coerce_value behaviour)."""
    if value is None:
        return None
    normalized = type_name.lower()
    if "numeric" in normalized or "decimal" in normalized:
        return Decimal(str(value))
    if normalized == "date":
        return date.fromisoformat(str(value))
    if "int" in normalized:
        return int(value)
    return value


# (position, type_name, value) triples — engine.bind is decoupled from the pydantic models.
ParamTriples = list[tuple[str, str, Any]]


def connect_target(conn_str: str, engine: TargetEngine, *, autocommit: bool = True) -> Any:
    """Open a connection to the target engine. For duckdb, an on-disk file is opened read-only
    (the pipeline only reads the target); ``:memory:`` / empty opens writable for tests."""
    if engine == "duckdb":
        import duckdb

        read_only = conn_str not in (":memory:", "")
        return duckdb.connect(conn_str, read_only=read_only)
    import psycopg

    return psycopg.connect(conn_str, autocommit=autocommit)


class Dialect(Protocol):
    def bind(self, sql: str, params: ParamTriples) -> tuple[str, list[Any]]: ...
    def set_statement_timeout(self, cursor: Any, timeout_ms: int) -> None: ...
    def begin_read_only(self, connection: Any) -> bool: ...
    def describe(self, cursor: Any) -> list[ColumnShape]: ...


class PostgresDialect:
    def bind(self, sql: str, params: ParamTriples) -> tuple[str, list[Any]]:
        values_by_position = {pos: _coerce(t, v) for pos, t, v in params}
        values: list[Any] = []

        def replace(match: re.Match[str]) -> str:
            position = f"${match.group(1)}"
            if position not in values_by_position:
                raise ValueError(f"Missing parameter value for {position}")
            values.append(values_by_position[position])
            return "%s"

        return _PARAMETER_RE.sub(replace, sql), values

    def set_statement_timeout(self, cursor: Any, timeout_ms: int) -> None:
        cursor.execute(f"SET LOCAL statement_timeout = {int(timeout_ms)}")

    def begin_read_only(self, connection: Any) -> bool:
        connection.execute(
            "BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
        )
        return True

    def describe(self, cursor: Any) -> list[ColumnShape]:
        return [
            ColumnShape(name=column.name, type_code=str(column.type_code))
            for column in (cursor.description or [])
        ]


class DuckDbDialect:
    def bind(self, sql: str, params: ParamTriples) -> tuple[str, list[Any]]:
        # DuckDB binds $N positionally by index (a repeated $1 reuses one value), so pass one
        # coerced value per distinct position ordered by index; the SQL keeps its $N markers.
        by_index = {int(pos[1:]): _coerce(t, v) for pos, t, v in params}
        ordered = [by_index[i] for i in sorted(by_index)]
        return sql, ordered

    def set_statement_timeout(self, cursor: Any, timeout_ms: int) -> None:
        return  # DuckDB has no per-statement SET LOCAL statement_timeout

    def begin_read_only(self, connection: Any) -> bool:
        return False  # read-only file connection; no explicit snapshot transaction

    def describe(self, cursor: Any) -> list[ColumnShape]:
        return [
            ColumnShape(name=str(entry[0]), type_code=str(entry[1]))
            for entry in (cursor.description or [])
        ]


def dialect_for(engine: TargetEngine) -> Dialect:
    return DuckDbDialect() if engine == "duckdb" else PostgresDialect()


def supports_adversarial_gate(engine: TargetEngine) -> bool:
    return engine == "postgres"
