"""config/rocket.py: Rocket — dry_mass, reference_area, reference_diameter, length, cg_dry,
inertia_dry, geometry, aero (§5.1). `geometry`/`inertia_dry` stay plain JSON-safe mappings (§5.1's
rules): the exact breakdown of nose/body/fins is a later ticket's concern, not RP-004's.
"""

import pytest

from rocket_physics.config.rocket import Rocket
from rocket_physics.errors import ConfigError


def _make_rocket() -> dict:
    return {
        "dry_mass": 5.0,
        "reference_area": 0.02,
        "reference_diameter": 0.15,
        "length": 1.2,
        "cg_dry": 0.6,
        "inertia_dry": {"roll": 0.01, "pitch": 1.5, "yaw": 1.5},
        "geometry": {"nose_length": 0.3, "body_length": 0.8, "fin_count": 4.0},
        "aero": {"name": "constant"},
    }


def test_a_well_formed_rocket_validates() -> None:
    rocket = Rocket.model_validate(_make_rocket())
    assert rocket.dry_mass == 5.0
    assert rocket.aero.family == "aerodynamics"


def test_rocket_rejects_a_non_positive_dry_mass() -> None:
    data = _make_rocket()
    data["dry_mass"] = 0.0
    with pytest.raises(ConfigError):
        Rocket.validate(data)


def test_rocket_rejects_a_non_positive_reference_diameter() -> None:
    data = _make_rocket()
    data["reference_diameter"] = 0.0
    with pytest.raises(ConfigError):
        Rocket.validate(data)


def test_rocket_round_trips_through_a_plain_dict() -> None:
    rocket = Rocket.model_validate(_make_rocket())
    round_tripped = Rocket.model_validate(rocket.model_dump())
    assert round_tripped == rocket
