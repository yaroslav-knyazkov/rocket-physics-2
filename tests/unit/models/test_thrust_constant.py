"""models/thrust/constant.py: the test adapter — constant thrust, independent of time or
ambient pressure. §4.2's own example signature: `ThrustModel.thrust(t, ambient_pressure)`.
"""

import numpy as np

from rocket_physics.models.protocols import ThrustModel
from rocket_physics.models.thrust.constant import ConstantThrust, ConstantThrustConfig


def test_constant_thrust_satisfies_the_thrust_model_protocol() -> None:
    assert isinstance(ConstantThrust(ConstantThrustConfig(thrust_n=2000.0)), ThrustModel)


def test_constant_thrust_is_independent_of_time_and_pressure() -> None:
    adapter = ConstantThrust(ConstantThrustConfig(thrust_n=2000.0))
    t = np.array([0.0, 1.0, 2.0])
    pressure = np.array([101325.0, 50000.0, 0.0])
    np.testing.assert_allclose(adapter.thrust(t, pressure), [2000.0, 2000.0, 2000.0])


def test_constant_thrust_batch_matches_scalar_per_member() -> None:
    adapter = ConstantThrust(ConstantThrustConfig(thrust_n=500.0))
    t = np.array([[0.0, 1.0], [2.0, 3.0]])
    pressure = np.zeros_like(t)
    batch_result = adapter.thrust(t, pressure)
    for i in range(t.shape[0]):
        np.testing.assert_allclose(batch_result[i], adapter.thrust(t[i], pressure[i]))
