# SPDX-License-Identifier: GPL-3.0-or-later
"""The drift corpus scenarios must trigger their intended deterministic rules.

Keep these SQL constants in sync with tpch-generator/drift_workload.py
(_drift_scenario_specs). The drift experiment depends on the rule path only.
"""
from app.rules.engine import apply_rule_candidates

# Note: the original plan used nation n1/n2 dual aliases but the _table_aliases helper
# maps both to 'nation', causing the greedy join chain to consume n2's predicate when
# joining supplier and leaving n2 unresolvable (rule returns None). Adjusted to a single
# nation alias (8 TPC-H tables). The alternate-order rule still fires and produces a
# different join order from the normal join rule.
RW_DRIFT_01C = """
SELECT
  n.n_name AS customer_nation,
  SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM region r, nation n, customer c, orders o, lineitem l, supplier s, part p, partsupp ps
WHERE c.c_nationkey = n.n_nationkey
  AND n.n_regionkey = r.r_regionkey
  AND o.o_custkey = c.c_custkey
  AND l.l_orderkey = o.o_orderkey
  AND s.s_suppkey = l.l_suppkey
  AND p.p_partkey = l.l_partkey
  AND ps.ps_partkey = p.p_partkey
  AND ps.ps_suppkey = s.s_suppkey
  AND r.r_name = $1::text
  AND o.o_orderdate >= $2::date
  AND o.o_orderdate < $3::date
  AND p.p_type LIKE $4::text
GROUP BY n.n_name;
"""

RW_DRIFT_NCC = """
SELECT
  n.n_name AS customer_nation,
  SUM(l.l_extendedprice * (1 - l.l_discount)) AS revenue
FROM region r, nation n, customer c, orders o, lineitem l, part p, partsupp ps, supplier s
WHERE ps.ps_suppkey = s.s_suppkey
  AND s.s_suppkey = l.l_suppkey
  AND l.l_orderkey = o.o_orderkey
  AND o.o_custkey = c.c_custkey
  AND c.c_nationkey = n.n_nationkey
  AND n.n_regionkey = r.r_regionkey
  AND p.p_partkey = l.l_partkey
  AND ps.ps_partkey = p.p_partkey
  AND r.r_name = $1::text
  AND o.o_orderdate >= $2::date
  AND o.o_orderdate < $3::date
  AND p.p_type LIKE $4::text
GROUP BY n.n_name;
"""

RW_DRIFT_01E = """
SELECT SUM(t.l_quantity) AS total_quantity
FROM (
  SELECT l_quantity, l_extendedprice, l_discount, l_tax, l_comment
  FROM lineitem
  WHERE l_shipdate >= $1::date
    AND l_shipdate < $2::date
) AS t;
"""

RW_DRIFT_NCE = """
SELECT SUM(t.l_extendedprice) AS total_revenue
FROM (
  SELECT l_extendedprice, l_quantity, l_discount, l_tax, l_comment
  FROM lineitem
  WHERE l_shipdate >= $1::date
    AND l_shipdate < $2::date
) AS t;
"""


def _source_details(sql: str, families: list[str]) -> set[str]:
    candidates, _ = apply_rule_candidates(sql, max_candidates=50, allowed_rule_families=families)
    return {candidate.source_detail for candidate in candidates}


def test_drift_c_scenarios_trigger_alternate_order_rule() -> None:
    assert "rule:implicit_to_explicit_join_alternate_order" in _source_details(RW_DRIFT_01C, ["C"])
    assert "rule:implicit_to_explicit_join_alternate_order" in _source_details(RW_DRIFT_NCC, ["C"])


def test_drift_e_scenarios_trigger_column_prune_rule() -> None:
    assert "rule:subquery_column_prune" in _source_details(RW_DRIFT_01E, ["E"])
    assert "rule:subquery_column_prune" in _source_details(RW_DRIFT_NCE, ["E"])


def test_drift_scenarios_pass_structural_validation() -> None:
    for sql, families in (
        (RW_DRIFT_01C, ["C"]),
        (RW_DRIFT_NCC, ["C"]),
        (RW_DRIFT_01E, ["E"]),
        (RW_DRIFT_NCE, ["E"]),
    ):
        candidates, _ = apply_rule_candidates(
            sql, max_candidates=50, allowed_rule_families=families
        )
        assert candidates, f"No rule candidates produced for families {families}"
        assert any(candidate.structural_validation.passed for candidate in candidates)


# Family "m" seeded FILTER rewrites: a 3-correlated-subquery baseline collapsed into one
# filtered scan. Keep in sync with tpch-generator/drift_workload.py _drift_scenario_specs.
RW_DRIFT_01M_BASE = """
SELECT
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_shipmode = $1::text
     AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS mode1_revenue,
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_shipmode = $2::text
     AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS mode2_revenue,
  (SELECT SUM(l_extendedprice) FROM lineitem
   WHERE l_shipmode = $3::text
     AND l_shipdate >= $4::date AND l_shipdate < $5::date) AS mode3_revenue;
"""

RW_DRIFT_01M_CANDIDATE = """
SELECT
  SUM(l_extendedprice) FILTER (WHERE l_shipmode = $1::text) AS mode1_revenue,
  SUM(l_extendedprice) FILTER (WHERE l_shipmode = $2::text) AS mode2_revenue,
  SUM(l_extendedprice) FILTER (WHERE l_shipmode = $3::text) AS mode3_revenue
FROM lineitem
WHERE l_shipdate >= $4::date AND l_shipdate < $5::date;
"""


def test_seeded_filter_candidate_builds_and_validates() -> None:
    from app.rules.engine import build_candidate_response

    response = build_candidate_response(
        RW_DRIFT_01M_BASE,
        RW_DRIFT_01M_CANDIDATE,
        source_type="seeded",
        source_detail="seeded:rw-drift-filter",
        applied_rules=[],
    )
    validation = response.structural_validation
    assert validation.passed
    assert validation.in_fragment
    assert validation.output_columns_match
    assert validation.output_labels_match
    assert response.canonical_hash
    # Parameter positions are preserved between baseline and the seeded rewrite.
    mapping = response.parameter_mapping
    assert mapping.original_positions == mapping.rewritten_positions
    assert mapping.original_positions == ["$1", "$2", "$3", "$4", "$5"]
