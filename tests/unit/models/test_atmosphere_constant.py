"""models/atmosphere/constant.py: the test adapter — constant density regardless of altitude.

Seam: `ConstantAtmosphere(ConstantAtmosphereConfig(...)).state(altitude) -> AtmosphereState`.
Satisfying `AtmosphereModel` with a trivial adapter is the whole point of Seam 3 (§4.2): a later
model test can hold this constant and vary only the one thing it's testing.
"""

import numpy as np

from rocket_physics.models.atmosphere.constant import (
    ConstantAtmosphere,
    ConstantAtmosphereConfig,
)
from rocket_physics.models.protocols import AtmosphereModel


def test_constant_atmosphere_satisfies_the_atmosphere_model_protocol() -> None:
    adapter = ConstantAtmosphere(ConstantAtmosphereConfig(density_kg_m3=1.225))
    assert isinstance(adapter, AtmosphereModel)


def test_constant_atmosphere_returns_the_same_density_at_every_altitude() -> None:
    adapter = ConstantAtmosphere(ConstantAtmosphereConfig(density_kg_m3=1.225))
    altitude = np.array([0.0, 1000.0, 10000.0])
    state = adapter.state(altitude)
    np.testing.assert_allclose(state.density, [1.225, 1.225, 1.225])


def test_constant_atmosphere_batch_matches_scalar_per_member() -> None:
    # D3's mandatory property: f(batch)[i] == f(batch[i]).
    adapter = ConstantAtmosphere(ConstantAtmosphereConfig(density_kg_m3=0.9))
    batch = np.array([[0.0, 100.0], [500.0, 5000.0]])
    batch_result = adapter.state(batch)
    for i in range(batch.shape[0]):
        single_result = adapter.state(batch[i])
        np.testing.assert_allclose(batch_result.density[i], single_result.density)
