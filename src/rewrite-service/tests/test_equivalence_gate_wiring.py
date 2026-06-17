from app.api.models import EquivalenceConfig, EquivalenceRequest
from app.validation.equivalence import _maybe_run_adversarial_gate


def _request(**overrides):
    base = dict(request_id="r", candidate_id="c",
                original_sql="SELECT 1 FROM li", candidate_sql="SELECT 1 FROM li",
                parameter_sets=[], config=EquivalenceConfig())
    base.update(overrides)
    return EquivalenceRequest(**base)


def test_gate_skipped_when_disabled() -> None:
    assert _maybe_run_adversarial_gate("host=invalid", _request()) is None


def test_gate_skipped_when_no_schema_context() -> None:
    cfg = EquivalenceConfig()
    cfg.adversarial.enabled = True
    assert _maybe_run_adversarial_gate("host=invalid", _request(config=cfg)) is None


def test_gate_returns_error_status_instead_of_raising_on_failure() -> None:
    # The gate is default-off, supplementary evidence; a failure inside it (here an
    # unreachable database) must never turn the validate-equivalence endpoint into a 500.
    # It must degrade to a structured ERROR verdict the caller can record.
    cfg = EquivalenceConfig()
    cfg.adversarial.enabled = True
    schema = {"tables": [{
        "name": "li",
        "columns": [{"name": "id", "type": "integer", "nullable": False,
                     "ordinal_position": 1}],
        "constraints": [],
    }]}
    result = _maybe_run_adversarial_gate(
        "host=127.0.0.1 port=1 dbname=x user=x password=x connect_timeout=1",
        _request(config=cfg, schema_context=schema,
                 original_sql="SELECT id FROM li", candidate_sql="SELECT id FROM li"),
    )
    assert result is not None
    assert result.attempted is True
    assert result.status == "ERROR"
    assert "error" in result.diagnostics


def test_parameter_signature_accepts_position_and_type_only() -> None:
    # The .NET runner sends parameter_signature entries as {position, type}; the gate
    # synthesizes its own adversarial values from the type, so no value is supplied.
    # Requiring a value here previously rejected every gate-recorded request with HTTP 422.
    request = _request(parameter_signature=[
        {"position": "$1", "type": "date"},
        {"position": "$2", "type": "numeric"},
    ])
    assert [(p.position, p.type) for p in request.parameter_signature] == [
        ("$1", "date"), ("$2", "numeric")]
