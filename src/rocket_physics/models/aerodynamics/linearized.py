"""`models/aerodynamics/linearized.py` -- the first real `AeroModel` adapter (§4.2 Seam 3, RP-016):
coefficients linear in incidence, `aerodynamics.tex` lines 126-139's own degenerate case, `C_Z =
C_{Z_alpha} * alpha_z` and `C_X = C_{X_0} + O(alpha^2)` truncated to the constant term. `controls`
is accepted (protocol-required) but unused -- nothing in this family is actuation-dependent yet.

Unused by M1 (§5.4.1 is zero-lift/zero-drag by construction, `simulations/flight.py` hard-wires
`drag=lambda t, v: 0.0` rather than reading any aero adapter) -- wiring this into an RHS is a
later ticket's job.

Docs: dev/docs/latex/models/aerodynamics.tex (§8.1, RP-007); no `Implements:` line yet.
"""

from __future__ import annotations

import numpy as np
import pydantic

from rocket_physics.models.protocols import AeroCoefficients, ControlState, FlowState


class LinearizedAeroConfig(pydantic.BaseModel):
    c_x0: float
    c_z_alpha: float


class LinearizedAero:
    """Stateless (I4)."""

    def __init__(self, config: LinearizedAeroConfig) -> None:
        self._c_x0 = config.c_x0
        self._c_z_alpha = config.c_z_alpha

    def coefficients(self, flow: FlowState, controls: ControlState) -> AeroCoefficients:
        """`C_X` (axial) maps to `drag`, `C_Z` (transverse) maps to `lift` -- aerodynamics.tex's
        own sign convention (lines 28-34: `A_z = -q_bar * S_ref * C_Z`) taken at face value, since
        nothing upstream reads this adapter yet to cross-check against."""
        del controls  # unused: nothing in this family is actuation-dependent yet
        alpha = np.asarray(flow.angle_of_attack, dtype=float)
        drag = np.full_like(alpha, self._c_x0)
        lift = self._c_z_alpha * alpha
        return AeroCoefficients(drag=drag, lift=lift)
