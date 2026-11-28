"""config/environment.py: Environment — atmosphere/wind/gravity, each a names-only
ModelSelection (§5.1).
"""

from rocket_physics.config.environment import Environment


def _make_environment() -> dict:
    return {
        "atmosphere": {"name": "constant", "params": {"density_kg_m3": 1.225}},
        "wind": {"name": "zero"},
        "gravity": {"name": "constant", "params": {"magnitude_m_s2": 9.80665}},
    }


def test_a_well_formed_environment_validates_and_fixes_each_slots_family() -> None:
    env = Environment.model_validate(_make_environment())
    assert env.atmosphere.family == "atmosphere"
    assert env.wind.family == "wind"
    assert env.gravity.family == "gravity"


def test_environment_round_trips_through_a_plain_dict() -> None:
    env = Environment.model_validate(_make_environment())
    round_tripped = Environment.model_validate(env.model_dump())
    assert round_tripped == env


def test_environment_validation_forwards_known_names_context_to_each_slot() -> None:
    context = {
        "known_names": {
            "atmosphere": {"constant"},
            "wind": {"zero"},
            "gravity": {"constant"},
        }
    }
    Environment.model_validate(_make_environment(), context=context)
