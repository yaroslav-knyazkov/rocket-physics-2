"""Provenance: package version, git describe, schema version, seed, model selection, integrator
name and step size (§10) — "a number without provenance is not a result."

Seam: constructing a Provenance and reading it back through to_dict().
"""

import json

from rocket_physics.types.results import Provenance


def _make_provenance() -> Provenance:
    return Provenance(
        package_version="0.1.0",
        git_describe="v0.1.0-3-gabc1234",
        schema_version=1,
        seed=42,
        model_selection={"atmosphere": "isa", "gravity": "constant"},
        integrator_name="rk4",
        step_size=0.01,
    )


def test_to_dict_is_json_safe_and_round_trips() -> None:
    prov = _make_provenance()
    payload = json.loads(json.dumps(prov.to_dict()))
    assert payload == {
        "package_version": "0.1.0",
        "git_describe": "v0.1.0-3-gabc1234",
        "schema_version": 1,
        "seed": 42,
        "model_selection": {"atmosphere": "isa", "gravity": "constant"},
        "integrator_name": "rk4",
        "step_size": 0.01,
    }
