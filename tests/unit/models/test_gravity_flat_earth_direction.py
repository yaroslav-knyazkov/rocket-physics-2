"""models/gravity/flat_earth_direction.py: the `gravity_direction` test adapter — direction is
fixed once and for all (`-e_up`, gravity.tex line 65-69), independent of position and therefore
of time. Unused by M1 (§17: M1's RHS only ever needs gravity's scalar magnitude); exists so a
later model can select a direction family at all.
"""

import numpy as np

from rocket_physics.models.gravity.flat_earth_direction import (
    FlatEarthDirection,
    FlatEarthDirectionConfig,
)
from rocket_physics.models.protocols import GravityDirectionModel


def test_flat_earth_direction_satisfies_the_gravity_direction_model_protocol() -> None:
    assert isinstance(FlatEarthDirection(FlatEarthDirectionConfig()), GravityDirectionModel)


def test_flat_earth_direction_is_independent_of_position() -> None:
    adapter = FlatEarthDirection(FlatEarthDirectionConfig())
    here = np.array([0.0, 0.0, 0.0])
    elsewhere = np.array([1234.5, -987.6, 5000.0])
    np.testing.assert_array_equal(adapter.direction(here), adapter.direction(elsewhere))


def test_flat_earth_direction_points_down() -> None:
    # gravity.tex line 65-69: \hat{g} = \hat{e}_gz -- the downward NED ground-frame vertical
    # (x=North, y=East, z=Down), so the z-component of the unit vector is positive.
    adapter = FlatEarthDirection(FlatEarthDirectionConfig())
    direction = adapter.direction(np.array([0.0, 0.0, 0.0]))
    np.testing.assert_allclose(np.linalg.norm(direction), 1.0)
    assert direction[-1] > 0.0
