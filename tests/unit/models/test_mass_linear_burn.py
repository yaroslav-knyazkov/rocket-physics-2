"""models/mass/linear_burn.py: the first real `MassModel` adapter (§4.2 Seam 3).

Not registered in `register_builtin_adapters` (RP-006's registry; its own exhaustive test locks
the registry to exactly the five existing trivial entries) -- `simulations/flight.py` builds
this adapter directly from `Motor.propellant_mass`/`burn_time` (RP-008's own judgment call, see
its module docstring).
"""

from __future__ import annotations

import numpy as np

from rocket_physics.models.mass.linear_burn import LinearBurnMass, LinearBurnMassConfig
from rocket_physics.models.protocols import MassModel


def _adapter(propellant_mass_kg: float = 2.0, burn_time_s: float = 4.0) -> LinearBurnMass:
    return LinearBurnMass(
        LinearBurnMassConfig(propellant_mass_kg=propellant_mass_kg, burn_time_s=burn_time_s)
    )


def test_linear_burn_mass_satisfies_the_mass_model_protocol() -> None:
    assert isinstance(_adapter(), MassModel)


def test_flow_rate_is_constant_during_the_burn() -> None:
    adapter = _adapter(propellant_mass_kg=2.0, burn_time_s=4.0)
    t = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    np.testing.assert_allclose(adapter.flow_rate(t), [0.5, 0.5, 0.5, 0.5, 0.5])


def test_flow_rate_is_zero_before_ignition_and_after_burnout() -> None:
    adapter = _adapter(propellant_mass_kg=2.0, burn_time_s=4.0)
    t = np.array([-1.0, 4.5, 10.0])
    np.testing.assert_allclose(adapter.flow_rate(t), [0.0, 0.0, 0.0])


def test_flow_rate_on_a_scalar_time_matches_the_array_case() -> None:
    adapter = _adapter(propellant_mass_kg=2.0, burn_time_s=4.0)
    assert adapter.flow_rate(np.array(1.0)) == 0.5
    assert adapter.flow_rate(np.array(5.0)) == 0.0


def test_flow_rate_batch_matches_scalar_per_member() -> None:
    # D3's mandatory property: f(batch)[i] == f(batch[i]).
    adapter = _adapter(propellant_mass_kg=2.0, burn_time_s=4.0)
    t = np.array([[0.0, 1.0], [4.0, 5.0]])
    batch_result = adapter.flow_rate(t)
    for i in range(t.shape[0]):
        np.testing.assert_allclose(batch_result[i], adapter.flow_rate(t[i]))


def test_flow_rate_ignores_the_thrust_argument() -> None:
    # Regression for the MassModel.flow_rate(t) -> flow_rate(t, thrust) protocol change: the
    # constant-rate burn must keep giving the same answer whether thrust is omitted or passed
    # (any shape, any value) -- it is wired into the protocol but never consulted.
    adapter = _adapter(propellant_mass_kg=2.0, burn_time_s=4.0)
    t = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    without_thrust = adapter.flow_rate(t)
    with_thrust = adapter.flow_rate(t, thrust=np.array([123.0, -5.0, 0.0, 999.0, 1.0]))
    np.testing.assert_allclose(with_thrust, without_thrust)
