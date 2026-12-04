"""models/aerodynamics/linearized.py: the first real `AeroModel` adapter (§4.2 Seam 3, RP-016) --
`C_Z = c_z_alpha * angle_of_attack`, `C_X = c_x0` (aerodynamics.tex lines 164-170, the linearized
coefficients' own degenerate case being a zero slope). Unused by M1 (§5.4.1 is zero-lift/zero-drag
by construction); exists so a later ticket can wire an aero adapter into an RHS.
"""

from __future__ import annotations

import numpy as np

from rocket_physics.models.aerodynamics.linearized import LinearizedAero, LinearizedAeroConfig
from rocket_physics.models.protocols import AeroModel, ControlState, FlowState


def _flow(angle_of_attack: np.ndarray, mach: np.ndarray | None = None) -> FlowState:
    alpha = np.asarray(angle_of_attack, dtype=float)
    if mach is None:
        mach = np.zeros_like(alpha)
    return FlowState(mach=np.asarray(mach, dtype=float), angle_of_attack=alpha)


def test_linearized_aero_satisfies_the_aero_model_protocol() -> None:
    adapter = LinearizedAero(LinearizedAeroConfig(c_x0=0.3, c_z_alpha=2.5))
    assert isinstance(adapter, AeroModel)


def test_linearized_aero_lift_is_c_z_alpha_times_angle_of_attack() -> None:
    adapter = LinearizedAero(LinearizedAeroConfig(c_x0=0.3, c_z_alpha=2.5))
    alpha = np.array([0.0, 0.01, -0.02])
    result = adapter.coefficients(_flow(alpha), ControlState(values={}))
    np.testing.assert_allclose(result.lift, 2.5 * alpha)


def test_linearized_aero_drag_is_c_x0_regardless_of_angle_of_attack() -> None:
    adapter = LinearizedAero(LinearizedAeroConfig(c_x0=0.3, c_z_alpha=2.5))
    alpha = np.array([0.0, 0.01, -0.02])
    result = adapter.coefficients(_flow(alpha), ControlState(values={}))
    np.testing.assert_allclose(result.drag, [0.3, 0.3, 0.3])


def test_linearized_aero_ignores_controls() -> None:
    adapter = LinearizedAero(LinearizedAeroConfig(c_x0=0.3, c_z_alpha=2.5))
    alpha = np.array([0.01])
    without_controls = adapter.coefficients(_flow(alpha), ControlState(values={}))
    with_controls = adapter.coefficients(
        _flow(alpha), ControlState(values={"airbrake": np.array([0.5])})
    )
    np.testing.assert_allclose(without_controls.drag, with_controls.drag)
    np.testing.assert_allclose(without_controls.lift, with_controls.lift)
