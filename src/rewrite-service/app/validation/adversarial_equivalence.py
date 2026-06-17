from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import psycopg

from app.api.models import ParameterSet, ParameterValue
from app.validation.equivalence import _bind_sql, _row_counter
from app.validation.instance_generator import Instance, generate_instances
from app.validation.schema_slice import SchemaSlice, render_temp_ddl


@dataclass(frozen=True)
class GateDecision:
    status: str
    instances_tried: int
    valid_instances: int
    witness: dict[str, Any] | None
    diagnostics: dict[str, Any]
    elapsed_ms: float


def _insert_instance(
    connection: psycopg.Connection[Any], slice_: SchemaSlice, instance: Instance
) -> None:
    for name in slice_.creation_order():
        rows = instance.get(name, [])
        if not rows:
            continue
        table = slice_.tables[name]
        col_names = [c.name for c in table.columns]
        placeholders = ", ".join(["%s"] * len(col_names))
        sql = f"INSERT INTO {name} ({', '.join(col_names)}) VALUES ({placeholders})"
        with connection.cursor() as cur:
            for row in rows:
                cur.execute(sql, [row.get(c) for c in col_names])


def _run(
    connection: psycopg.Connection[Any], sql: str, param_set: ParameterSet
) -> list[tuple[Any, ...]]:
    bound, values = _bind_sql(sql, param_set)
    with connection.cursor() as cur:
        cur.execute("SET LOCAL statement_timeout = 10000")
        if values:
            cur.execute(bound, values)
        else:
            cur.execute(bound)
        return [tuple(r) for r in cur.fetchall()]


def _adversarial_param_set(parameter_signature: list[dict[str, str]]) -> ParameterSet:
    params: list[ParameterValue] = []
    for sig in parameter_signature:
        t = sig["type"].lower()
        if "int" in t:
            value: Any = 1
        elif "numeric" in t or "decimal" in t or "real" in t or "double" in t:
            value = 1
        elif t == "date" or "timestamp" in t:
            value = "1995-01-02"
        elif "bool" in t:
            value = True
        else:
            value = "v1"
        params.append(ParameterValue(position=sig["position"], type=sig["type"], value=value))
    return ParameterSet(parameter_set_id="adversarial-0", parameters=params)


def _jsonable(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (int, float, str, bool)):
        return value
    return str(value)


def run_adversarial_gate(
    connection: psycopg.Connection[Any],
    *,
    original_sql: str,
    candidate_sql: str,
    parameter_signature: list[dict[str, str]],
    schema_slice: SchemaSlice,
    instance_budget: int,
    seed: int,
    float_epsilon: float = 1e-9,
) -> GateDecision:
    started = time.perf_counter()
    param_set = _adversarial_param_set(parameter_signature)
    ddl = render_temp_ddl(schema_slice)
    instances = generate_instances(schema_slice, seed=seed, budget=instance_budget)
    tried = 0
    valid = 0
    errors: list[str] = []

    for instance in instances:
        tried += 1
        try:
            connection.execute("SAVEPOINT gate_instance")
            for statement in ddl:
                connection.execute(statement)
            _insert_instance(connection, schema_slice, instance)
            original_rows = _run(connection, original_sql, param_set)
            candidate_rows = _run(connection, candidate_sql, param_set)
            valid += 1
            original_counter = _row_counter(original_rows, float_epsilon)
            candidate_counter = _row_counter(candidate_rows, float_epsilon)
            if original_counter != candidate_counter:
                witness = {
                    "instance": {
                        t: [list(map(_jsonable, r.values())) for r in rows]
                        for t, rows in instance.items()
                    },
                    "parameter_binding": [
                        {"position": p.position, "type": p.type, "value": _jsonable(p.value)}
                        for p in param_set.parameters
                    ],
                    "only_in_original": [
                        list(r) for r in (original_counter - candidate_counter)
                    ],
                    "only_in_candidate": [
                        list(r) for r in (candidate_counter - original_counter)
                    ],
                }
                connection.execute("ROLLBACK TO SAVEPOINT gate_instance")
                connection.execute("RELEASE SAVEPOINT gate_instance")
                return GateDecision(
                    "PROVEN_NEQ", tried, valid, witness, {"errors": errors},
                    (time.perf_counter() - started) * 1000,
                )
            connection.execute("ROLLBACK TO SAVEPOINT gate_instance")
            connection.execute("RELEASE SAVEPOINT gate_instance")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{type(exc).__name__}: {exc}")
            try:
                connection.execute("ROLLBACK TO SAVEPOINT gate_instance")
                connection.execute("RELEASE SAVEPOINT gate_instance")
            except Exception:  # noqa: BLE001
                pass

    elapsed = (time.perf_counter() - started) * 1000
    if valid == 0:
        return GateDecision("UNKNOWN", tried, valid, None, {"errors": errors}, elapsed)
    return GateDecision("EMPIRICAL_EQ", tried, valid, None, {"errors": errors}, elapsed)
