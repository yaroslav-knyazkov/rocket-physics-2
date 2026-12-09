"""models/thrust/curve.py: `ThrustCurve` -- a real tabulated-thrust-curve `ThrustModel`
(`thrust.tex` §model:thrust:magnitude, line 34-35: "T(t) is read from an interpolated static
(test-stand) thrust curve"), a `(time, thrust)` table with linear interpolation, the same
`np.interp`-over-one-axis shape `models/aerodynamics/tabulated.py::TabulatedAero` uses over
Mach number. `ambient_pressure` is accepted (protocol-required) but ignored -- the curve is
read at the pressure it was measured at; `PressureCorrectedThrust` is the adapter that corrects
for a different one.
"""

from __future__ import annotations

import numpy as np

from rocket_physics.models.protocols import ThrustModel
from rocket_physics.models.thrust.curve import ThrustCurve, ThrustCurveConfig


def _adapter() -> ThrustCurve:
    return ThrustCurve(
        ThrustCurveConfig(time_s=[0.0, 1.0, 2.0, 3.0], thrust_n=[0.0, 1000.0, 1000.0, 0.0])
    )


def test_thrust_curve_satisfies_the_thrust_model_protocol() -> None:
    assert isinstance(_adapter(), ThrustModel)


def test_thrust_curve_matches_the_table_at_its_own_nodes() -> None:
    adapter = _adapter()
    t = np.array([0.0, 1.0, 2.0, 3.0])
    ambient_pressure = np.zeros_like(t)
    np.testing.assert_allclose(adapter.thrust(t, ambient_pressure), [0.0, 1000.0, 1000.0, 0.0])


def test_thrust_curve_interpolates_between_nodes() -> None:
    adapter = _adapter()
    t = np.array([0.5, 2.5])
    ambient_pressure = np.zeros_like(t)
    np.testing.assert_allclose(adapter.thrust(t, ambient_pressure), [500.0, 500.0])


def test_thrust_curve_ignores_ambient_pressure() -> None:
    adapter = _adapter()
    t = np.array([0.5])
    low = adapter.thrust(t, np.array([0.0]))
    high = adapter.thrust(t, np.array([101325.0]))
    np.testing.assert_allclose(low, high)


def test_thrust_curve_batch_matches_scalar_per_member() -> None:
    adapter = _adapter()
    t = np.array([[0.5, 1.5], [2.5, 3.0]])
    ambient_pressure = np.zeros_like(t)
    batch_result = adapter.thrust(t, ambient_pressure)
    for i in range(t.shape[0]):
        np.testing.assert_allclose(batch_result[i], adapter.thrust(t[i], ambient_pressure[i]))
