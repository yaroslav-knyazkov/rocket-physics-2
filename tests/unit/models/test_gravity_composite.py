"""models/gravity/composite.py: `CompositeGravity` wraps one `GravityMagnitudeModel` + one
`GravityDirectionModel` behind a single object exposing both methods (§17) -- the shape
`simulations/flight.py`'s call site already expects (`gravity_adapter.magnitude`), extended with
`.direction` for whichever future RHS needs it. Assembled by the *caller*
(`simulations/flight.py::run_flight_from_scenario`), never stored in the registry as its own
entry.
"""

import numpy as np

from rocket_physics.models.gravity.composite import CompositeGravity
from rocket_physics.models.gravity.constant import (
    ConstantGravityMagnitude,
    ConstantGravityMagnitudeConfig,
)
from rocket_physics.models.gravity.flat_earth_direction import (
    FlatEarthDirection,
    FlatEarthDirectionConfig,
)
from rocket_physics.models.protocols import GravityDirectionModel, GravityMagnitudeModel


def _composite() -> CompositeGravity:
    magnitude = ConstantGravityMagnitude(ConstantGravityMagnitudeConfig(magnitude_m_s2=9.8))
    direction = FlatEarthDirection(FlatEarthDirectionConfig())
    return CompositeGravity(magnitude, direction)


def test_composite_gravity_delegates_magnitude_to_the_wrapped_magnitude_model() -> None:
    composite = _composite()
    altitude = np.array([0.0, 1000.0])
    np.testing.assert_allclose(composite.magnitude(altitude), [9.8, 9.8])


def test_composite_gravity_delegates_direction_to_the_wrapped_direction_model() -> None:
    composite = _composite()
    position = np.array([0.0, 0.0, 0.0])
    # NED ground frame (x=North, y=East, z=Down): "down" is +z.
    np.testing.assert_array_equal(composite.direction(position), [0.0, 0.0, 1.0])


def test_composite_gravity_satisfies_both_the_magnitude_and_direction_protocols() -> None:
    # Both checks hold because CompositeGravity implements both `magnitude` and `direction` as
    # ordinary (non-dunder) methods -- a `runtime_checkable` Protocol's isinstance check only
    # verifies the presence of the method names it declares, so an object exposing a superset of
    # methods satisfies every protocol whose required methods are a subset of what it has. This
    # is not conditioned on dunder methods at all; verified directly rather than assumed.
    composite = _composite()
    assert isinstance(composite, GravityMagnitudeModel)
    assert isinstance(composite, GravityDirectionModel)
