"""models/gravity/constant.py: the test adapter — constant gravitational magnitude, independent
of altitude. §13/§10's STANDARD_GRAVITY_M_S2 is the natural default, but this adapter must accept
any configured value — a downstream consumer's own convention is not this repo's concern (I6).
"""

import numpy as np

from rocket_physics.constants import STANDARD_GRAVITY_M_S2
from rocket_physics.models.gravity.constant import (
    ConstantGravityMagnitude,
    ConstantGravityMagnitudeConfig,
)
from rocket_physics.models.protocols import GravityMagnitudeModel


def test_constant_gravity_magnitude_satisfies_the_gravity_magnitude_model_protocol() -> None:
    config = ConstantGravityMagnitudeConfig(magnitude_m_s2=STANDARD_GRAVITY_M_S2)
    assert isinstance(ConstantGravityMagnitude(config), GravityMagnitudeModel)


def test_constant_gravity_magnitude_is_independent_of_altitude() -> None:
    adapter = ConstantGravityMagnitude(
        ConstantGravityMagnitudeConfig(magnitude_m_s2=STANDARD_GRAVITY_M_S2)
    )
    altitude = np.array([0.0, 10000.0, 100000.0])
    np.testing.assert_allclose(adapter.magnitude(altitude), [STANDARD_GRAVITY_M_S2] * 3)


def test_constant_gravity_magnitude_batch_matches_scalar_per_member() -> None:
    adapter = ConstantGravityMagnitude(ConstantGravityMagnitudeConfig(magnitude_m_s2=9.8))
    batch = np.array([[0.0, 1.0], [2.0, 3.0]])
    batch_result = adapter.magnitude(batch)
    for i in range(batch.shape[0]):
        np.testing.assert_allclose(batch_result[i], adapter.magnitude(batch[i]))
