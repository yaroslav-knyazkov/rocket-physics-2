"""Model protocols (Seam 3, §4.2): one `typing.Protocol` per family, array-in/array-out,
carrying the ensemble axis. The two given examples (atmosphere, thrust) anchor the array-shape
convention every family follows.
"""

import numpy as np

from rocket_physics.models.protocols import AtmosphereState


def test_atmosphere_state_holds_a_density_array() -> None:
    density = np.array([1.225, 1.1])
    state = AtmosphereState(density=density)
    np.testing.assert_array_equal(state.density, density)
