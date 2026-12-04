"""config/environment.py: Environment — atmosphere/wind/gravity, each a names-only
ModelSelection (§5.1), except gravity (§17, D2 option A) which is a nested composite of two
ModelSelections, {magnitude, direction}.
"""

from rocket_physics.config.environment import Environment


def _make_environment() -> dict:
    return {
        "atmosphere": {"name": "constant", "params": {"density_kg_m3": 1.225}},
        "wind": {"name": "zero"},
        "gravity": {
            "magnitude": {"name": "constant", "params": {"magnitude_m_s2": 9.80665}},
            "direction": {"name": "flat-earth"},
        },
    }


def test_a_well_formed_environment_validates_and_fixes_each_slots_family() -> None:
    env = Environment.model_validate(_make_environment())
    assert env.atmosphere.family == "atmosphere"
    assert env.wind.family == "wind"
    assert env.gravity.magnitude.family == "gravity_magnitude"
    assert env.gravity.direction.family == "gravity_direction"


def test_environment_round_trips_through_a_plain_dict() -> None:
    env = Environment.model_validate(_make_environment())
    round_tripped = Environment.model_validate(env.model_dump())
    assert round_tripped == env


def test_environment_validation_forwards_known_names_context_to_each_slot() -> None:
    context = {
        "known_names": {
            "atmosphere": {"constant"},
            "wind": {"zero"},
            "gravity_magnitude": {"constant"},
            "gravity_direction": {"flat-earth"},
        }
    }
    Environment.model_validate(_make_environment(), context=context)
