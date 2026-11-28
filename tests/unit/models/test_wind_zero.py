"""models/wind/zero.py: the test adapter — no wind, ever. Unused by M1 (no side force by
construction, §5.4.1); exists so a later model (M2+) test can hold wind constant at zero.
"""

import numpy as np

from rocket_physics.models.protocols import WindModel
from rocket_physics.models.wind.zero import ZeroWind, ZeroWindConfig


def test_zero_wind_satisfies_the_wind_model_protocol() -> None:
    assert isinstance(ZeroWind(ZeroWindConfig()), WindModel)


def test_zero_wind_is_always_exactly_zero() -> None:
    adapter = ZeroWind(ZeroWindConfig())
    altitude = np.array([0.0, 5000.0])
    t = np.array([0.0, 10.0])
    np.testing.assert_array_equal(adapter.velocity(altitude, t), [0.0, 0.0])


def test_zero_wind_batch_matches_scalar_per_member() -> None:
    adapter = ZeroWind(ZeroWindConfig())
    altitude = np.array([[0.0, 1.0], [2.0, 3.0]])
    t = np.array([[0.0, 1.0], [2.0, 3.0]])
    batch_result = adapter.velocity(altitude, t)
    for i in range(altitude.shape[0]):
        np.testing.assert_array_equal(batch_result[i], adapter.velocity(altitude[i], t[i]))
