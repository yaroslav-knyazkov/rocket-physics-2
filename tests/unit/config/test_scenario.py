"""config/scenario.py: Scenario — vehicle, motor, site, environment, control, dynamics,
integration, seed, schema_version (§5.1). The ticket's own tests: the fixture validates; each
rule violation raises ConfigError; Scenario -> dict -> Scenario is an exact round-trip; an
unknown model name in selection.py fails at validation time, not at run time.
"""

import tomllib
from pathlib import Path

import pytest

from rocket_physics.config.scenario import Scenario
from rocket_physics.config.schema_version import CURRENT_SCHEMA_VERSION
from rocket_physics.errors import ConfigError

DEMO_ROCKET_TOML = Path(__file__).resolve().parent.parent.parent / "data" / "demo_rocket.toml"


def _load_demo_rocket() -> dict:
    return tomllib.loads(DEMO_ROCKET_TOML.read_text(encoding="utf-8"))


def test_the_demo_rocket_fixture_validates() -> None:
    scenario = Scenario.validate(_load_demo_rocket())
    assert scenario.seed >= 0
    assert scenario.schema_version == CURRENT_SCHEMA_VERSION


def test_dynamics_must_be_one_of_the_three_state_layout_kinds() -> None:
    # Using the corrected point/planar/6dof naming (§5.4.1), not §5.1's stale
    # "3DOF|frozen-attitude|6DOF" wording — flagged as a judgment call in the RP-004 report.
    data = _load_demo_rocket()
    data["dynamics"] = "not-a-real-layout"
    with pytest.raises(ConfigError):
        Scenario.validate(data)


def test_scenario_to_dict_to_scenario_is_an_exact_round_trip() -> None:
    scenario = Scenario.validate(_load_demo_rocket())
    round_tripped = Scenario.model_validate(scenario.model_dump())
    assert round_tripped == scenario


def test_an_unknown_model_name_fails_at_validation_time_against_the_real_registry() -> None:
    # Tests are not layering-constrained the way src/ is (§4.1) — importing the real registry
    # here is exactly how this assertion earns its "against the model registry" wording.
    from rocket_physics.models.registry import ModelRegistry, register_builtin_adapters

    registry = ModelRegistry()
    register_builtin_adapters(registry)
    known_names: dict[str, set[str]] = {}
    for entry in registry.list():
        known_names.setdefault(entry.family, set()).add(entry.name)

    data = _load_demo_rocket()
    data["environment"]["atmosphere"]["name"] = "not-a-registered-model"
    with pytest.raises(ConfigError):
        Scenario.validate(data, context={"known_names": known_names})


def test_a_known_model_name_passes_against_the_real_registry() -> None:
    from rocket_physics.models.registry import ModelRegistry, register_builtin_adapters

    registry = ModelRegistry()
    register_builtin_adapters(registry)
    known_names: dict[str, set[str]] = {}
    for entry in registry.list():
        known_names.setdefault(entry.family, set()).add(entry.name)

    Scenario.validate(_load_demo_rocket(), context={"known_names": known_names})


def test_scenario_json_schema_is_a_json_schema_object() -> None:
    schema = Scenario.json_schema()
    assert schema["title"] == "Scenario"
    assert "properties" in schema
