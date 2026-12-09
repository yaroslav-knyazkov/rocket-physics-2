"""models/mass/from_curve.py: `FromCurveMass` -- thrust-curve-coupled depletion
(`thrust.tex` §model:thrust:depletion, "Thrust-curve coupled", line 90-115):

    mdot(t) = T(t) / (g0 * Isp)
    m(t) = m0 - (1/(g0*Isp)) * integral_0^t T(tau) dtau
    m_b = m0 - I_tot / (g0*Isp)

`flow_rate` takes `thrust` (the already-evaluated `T(t)` array) at call time rather than
holding its own `ThrustModel` reference -- `MassModel.flow_rate(t, thrust)`'s own protocol
shape already carries the current thrust value as a parameter, so there is nothing left for
the adapter itself to look up.
"""

from __future__ import annotations

import numpy as np
import pytest

from rocket_physics.errors import ModelError
from rocket_physics.models.mass.from_curve import FromCurveMass, FromCurveMassConfig
from rocket_physics.models.protocols import MassModel

G0 = 9.80665


def _adapter(specific_impulse_s: float = 200.0) -> FromCurveMass:
    return FromCurveMass(FromCurveMassConfig(specific_impulse_s=specific_impulse_s))


def test_from_curve_mass_satisfies_the_mass_model_protocol() -> None:
    assert isinstance(_adapter(), MassModel)


def test_flow_rate_matches_the_literal_formula() -> None:
    # mdot(t) = T(t) / (g0*Isp) -- hand-computed, independent of the implementation.
    adapter = _adapter(specific_impulse_s=200.0)
    thrust = np.array([0.0, 1000.0, 2000.0])
    t = np.array([0.0, 1.0, 2.0])
    expected = thrust / (G0 * 200.0)
    np.testing.assert_allclose(adapter.flow_rate(t, thrust), expected)


def test_flow_rate_raises_without_a_thrust_argument() -> None:
    # mdot(t) is not derivable from t alone for this adapter -- unlike LinearBurnMass, it must
    # not silently misbehave when called the "old" one-argument way.
    adapter = _adapter()
    with pytest.raises(ModelError):
        adapter.flow_rate(np.array([0.0, 1.0]))


def test_flow_rate_batch_matches_scalar_per_member() -> None:
    adapter = _adapter(specific_impulse_s=180.0)
    t = np.array([[0.0, 1.0], [2.0, 3.0]])
    thrust = np.array([[0.0, 500.0], [1000.0, 0.0]])
    batch_result = adapter.flow_rate(t, thrust)
    for i in range(t.shape[0]):
        np.testing.assert_allclose(batch_result[i], adapter.flow_rate(t[i], thrust[i]))


def test_burnout_mass_matches_the_total_impulse_formula() -> None:
    # m_b = m0 - I_tot/(g0*Isp), I_tot = integral_0^{t_b} T(t) dt -- a simple thrust curve with
    # a known total impulse (trapezoid: a 10 s burn ramping 0 N -> 2000 N -> 0 N, triangular,
    # I_tot = 0.5 * base * height = 0.5 * 10 * 2000 = 10000 N*s), integrated via the adapter's
    # own flow_rate on a fine grid and compared against the closed-form burnout mass.
    specific_impulse_s = 220.0
    adapter = _adapter(specific_impulse_s=specific_impulse_s)
    t_knots = np.array([0.0, 5.0, 10.0])
    thrust_knots = np.array([0.0, 2000.0, 0.0])
    total_impulse = np.trapezoid(thrust_knots, t_knots)
    assert total_impulse == pytest.approx(10000.0)

    t_fine = np.linspace(0.0, 10.0, 20001)
    thrust_fine = np.interp(t_fine, t_knots, thrust_knots)
    mdot_fine = adapter.flow_rate(t_fine, thrust_fine)
    depleted_mass = np.trapezoid(mdot_fine, t_fine)

    m0 = 50.0
    expected_burnout_mass = m0 - total_impulse / (G0 * specific_impulse_s)
    actual_burnout_mass = m0 - depleted_mass
    assert actual_burnout_mass == pytest.approx(expected_burnout_mass, rel=1e-6)
