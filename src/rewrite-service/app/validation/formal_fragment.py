from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass

_VOLATILE_RE = re.compile(
    r"\b(now|random|clock_timestamp|statement_timestamp|timeofday|nextval|currval|uuid_generate\w*)\s*\(",
    re.IGNORECASE,
)
_WINDOW_RE = re.compile(r"\bover\s*\(", re.IGNORECASE)
_RECURSIVE_RE = re.compile(r"\bwith\s+recursive\b", re.IGNORECASE)
_LIMIT_RE = re.compile(r"\blimit\b|\boffset\b", re.IGNORECASE)
_ORDER_RE = re.compile(r"\border\s+by\b", re.IGNORECASE)
_QUALIFIED_RE = re.compile(r"\b(from|join)\s+([a-zA-Z_]\w*)\.([a-zA-Z_]\w*)", re.IGNORECASE)


@dataclass(frozen=True)
class FragmentDecision:
    supported: bool
    reasons: list[str]


def _is_single_select(sql: str) -> bool:
    try:
        from pglast import parse_sql

        statements = parse_sql(sql)
    except Exception:
        return bool(re.match(r"\s*select\b", sql, re.IGNORECASE))
    if len(statements) != 1:
        return False
    stmt = statements[0].stmt
    return type(stmt).__name__ == "SelectStmt"


def classify_fragment(
    original_sql: str, candidate_sql: str, schema_context: Mapping[str, object]
) -> FragmentDecision:
    reasons: list[str] = []
    for label, sql in (("original", original_sql), ("candidate", candidate_sql)):
        if not _is_single_select(sql):
            reasons.append(f"{label}: not a single read-only SELECT")
        if _VOLATILE_RE.search(sql):
            reasons.append(f"{label}: volatile function not supported by the adversarial gate")
        if _WINDOW_RE.search(sql):
            reasons.append(f"{label}: window function not supported")
        if _RECURSIVE_RE.search(sql):
            reasons.append(f"{label}: recursive CTE not supported")
        if _LIMIT_RE.search(sql) and not _ORDER_RE.search(sql):
            reasons.append(f"{label}: LIMIT/OFFSET without a deterministic ORDER BY not supported")
        if _QUALIFIED_RE.search(sql):
            reasons.append(f"{label}: schema-qualified table name cannot be temp-shadowed")
    return FragmentDecision(supported=not reasons, reasons=reasons)
