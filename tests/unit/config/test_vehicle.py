"""config/vehicle.py: Vehicle — dry_mass, reference_area, length, cg_dry, inertia_dry, geometry,
aero (§5.1). `geometry`/`inertia_dry` stay plain JSON-safe mappings (§5.1's rules): the exact
breakdown of nose/body/fins is a later ticket's concern, not RP-004's.
"""

import pytest

from rocket_physics.config.vehicle import Vehicle
from rocket_physics.errors import ConfigError


def _make_vehicle() -> dict:
    return {
        "dry_mass": 5.0,
        "reference_area": 0.02,
        "length": 1.2,
        "cg_dry": 0.6,
        "inertia_dry": {"roll": 0.01, "pitch": 1.5, "yaw": 1.5},
        "geometry": {"nose_length": 0.3, "body_length": 0.8, "fin_count": 4.0},
        "aero": {"name": "constant"},
    }


def test_a_well_formed_vehicle_validates() -> None:
    vehicle = Vehicle.model_validate(_make_vehicle())
    assert vehicle.dry_mass == 5.0
    assert vehicle.aero.family == "aerodynamics"


def test_vehicle_rejects_a_non_positive_dry_mass() -> None:
    data = _make_vehicle()
    data["dry_mass"] = 0.0
    with pytest.raises(ConfigError):
        Vehicle.validate(data)


def test_vehicle_round_trips_through_a_plain_dict() -> None:
    vehicle = Vehicle.model_validate(_make_vehicle())
    round_tripped = Vehicle.model_validate(vehicle.model_dump())
    assert round_tripped == vehicle
