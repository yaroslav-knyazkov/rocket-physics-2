"""`dynamics/forces.py` -- L2: force assembly from model outputs (§7).

M1's RHS (`rhs_point.py`, §5.4.1) needs exactly the net axial force `T - D`: thrust and drag act
*exactly* along the velocity vector by construction, so there is no normal/lift component for
this module to assemble for M1. `drag_force` is the standard aerodynamic-drag magnitude, built
now so a future aero adapter's `Cd` feeds straight into it -- M1 itself always calls
`net_axial_force` with `drag=0` today (aerodynamics adapters exist since RP-016 --
`models/aerodynamics/linearized.py`, `tabulated.py` -- but are not wired into any RHS yet,
`models/README.md`) and never calls `drag_force` at all.
"""

from __future__ import annotations

import numpy as np


def net_axial_force(thrust: np.ndarray, drag: np.ndarray) -> np.ndarray:
    """`T - D`, along the velocity vector (§5.4.1) -- M1's only axial force; no normal/lift term
    exists in this model (angle of attack identically zero)."""
    return np.asarray(thrust) - np.asarray(drag)


def drag_force(
    *,
    density: np.ndarray,
    speed: np.ndarray,
    reference_area: float,
    drag_coefficient: np.ndarray,
) -> np.ndarray:
    """`0.5 * rho * V^2 * A_ref * Cd` -- the standard aerodynamic-drag magnitude. Not yet called
    by any RHS in this package (aerodynamics adapters exist since RP-016 but are not wired into
    any RHS yet, `models/README.md`); built now so the first real aero adapter has a
    force-assembly function to feed into, per this module's own purpose ("force assembly from
    model outputs")."""
    return (
        0.5
        * np.asarray(density)
        * np.asarray(speed) ** 2
        * reference_area
        * np.asarray(drag_coefficient)
    )
