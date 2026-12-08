"""models/aerodynamics/tabulated.py: shape-only `AeroModel` scaffold (§4.2 Seam 3, RP-016) --
drag/lift coefficients interpolated over Mach number only, `np.interp`. `aerodynamics.tex` line
297 explicitly defers the real interpolation scheme (dimensionality, data source, out-of-support
behaviour) -- this is the minimal shape that satisfies the protocol, not a validated model.
"""

from __future__ import annotations

import numpy as np

from rocket_physics.models.aerodynamics.tabulated import TabulatedAero, TabulatedAeroConfig
from rocket_physics.models.protocols import AeroModel, ControlState, FlowState


def _flow(mach: np.ndarray) -> FlowState:
    mach_arr = np.asarray(mach, dtype=float)
    return FlowState(mach=mach_arr, angle_of_attack=np.zeros_like(mach_arr))


def test_tabulated_aero_satisfies_the_aero_model_protocol() -> None:
    adapter = TabulatedAero(TabulatedAeroConfig(mach=[0.0, 1.0, 2.0], cx=[0.3, 0.3, 0.6]))
    assert isinstance(adapter, AeroModel)


def test_tabulated_aero_drag_interpolates_cx_over_mach() -> None:
    adapter = TabulatedAero(TabulatedAeroConfig(mach=[0.0, 1.0, 2.0], cx=[0.3, 0.3, 0.6]))
    result = adapter.coefficients(_flow(np.array([0.5, 1.5])), ControlState(values={}))
    np.testing.assert_allclose(result.drag, [0.3, 0.45])


def test_tabulated_aero_lift_is_zero_when_cz_is_not_supplied() -> None:
    adapter = TabulatedAero(TabulatedAeroConfig(mach=[0.0, 1.0, 2.0], cx=[0.3, 0.3, 0.6]))
    result = adapter.coefficients(_flow(np.array([0.5, 1.5])), ControlState(values={}))
    np.testing.assert_allclose(result.lift, [0.0, 0.0])


def test_tabulated_aero_lift_interpolates_cz_over_mach_when_supplied() -> None:
    adapter = TabulatedAero(
        TabulatedAeroConfig(mach=[0.0, 1.0, 2.0], cx=[0.3, 0.3, 0.6], cz=[0.0, 2.0, 4.0])
    )
    result = adapter.coefficients(_flow(np.array([0.5, 1.5])), ControlState(values={}))
    np.testing.assert_allclose(result.lift, [1.0, 3.0])


def test_tabulated_aero_ignores_controls() -> None:
    adapter = TabulatedAero(TabulatedAeroConfig(mach=[0.0, 1.0, 2.0], cx=[0.3, 0.3, 0.6]))
    mach = np.array([0.5])
    without_controls = adapter.coefficients(_flow(mach), ControlState(values={}))
    with_controls = adapter.coefficients(
        _flow(mach), ControlState(values={"airbrake": np.array([0.5])})
    )
    np.testing.assert_allclose(without_controls.drag, with_controls.drag)
    np.testing.assert_allclose(without_controls.lift, with_controls.lift)
