"""config/control.py: ControlSpec — law, sample_rate_hz, gains, actuator_limits, sensor (§5.1)."""

import pytest

from rocket_physics.config.control import ControlSpec
from rocket_physics.errors import ConfigError


def _make_control() -> dict:
    return {
        "law": "open-loop",
        "sample_rate_hz": 10.0,
        "gains": {"kp": 1.0},
        "actuator_limits": {"airbrake": 1.0},
        "sensor": {"name": "ideal"},
    }


def test_a_well_formed_control_spec_validates() -> None:
    control = ControlSpec.model_validate(_make_control())
    assert control.sensor.family == "sensors"


def test_control_spec_rejects_a_non_positive_sample_rate() -> None:
    data = _make_control()
    data["sample_rate_hz"] = 0.0
    with pytest.raises(ConfigError):
        ControlSpec.validate(data)


def test_control_spec_round_trips_through_a_plain_dict() -> None:
    control = ControlSpec.model_validate(_make_control())
    round_tripped = ControlSpec.model_validate(control.model_dump())
    assert round_tripped == control
