"""`dynamics/rhs_point.py` -- L2: M1, the zero-lift gravity turn (§5.4.1). **THE ONLY DYNAMICS
MODEL IN SCOPE** (RP-008).

Implements: eq:flight:newton
Implements: eq:flight:m1

Thrust and drag act *exactly* along the velocity vector, so the angle of attack is identically
zero and the vehicle's orientation *is* its velocity direction. Attitude is therefore present
but **kinematically derived -- there is no rotational equation and no torque anywhere in this
model**:

```
dV/dt = (T - D)/m - g*sin(theta)
dtheta/dt = -g*cos(theta) / V          # normal to the velocity -- gravity turn, no torque
dx/dt =  V*cos(theta)*cos(psi)
dy/dt =  V*cos(theta)*sin(psi)         # d = 3 only
dh/dt =  V*sin(theta)
dpsi/dt = 0                            # no side force -> heading constant
dm/dt = -mdot(t)
```

**This is NOT a frozen/fixed-attitude model.** A frozen-attitude model would hold `theta`
constant regardless of the velocity direction, which implies a non-zero angle of attack and a
lift force this model then ignores -- physically inconsistent, and a different model from this
one (the optional, deferred M2.5 `rhs_frozen.py` noted in `task-stage1.md`, not built here). M1
instead lets `theta` *follow* the velocity, so alpha = 0 is an identity, not an assumption
bolted on afterwards. Do not reinterpret this module's equations to hold `theta` fixed.

**Dimension-parametric** (`d in {1, 2, 3}`, `types/state.py`'s `point_state`): one
implementation covers vertical ascent (`d=1`, `theta` is identically `pi/2` and is not a stored
state column, so the `dtheta/dt` equation drops out entirely), the planar gravity turn (`d=2`,
`theta` is a real state) and the 3D case (`d=3`, where `psi` is a real state but constant --
d=3 buys *orientation of the trajectory plane*, not out-of-plane motion).

**The `V -> 0` guard.** `dtheta/dt` is singular at `V = 0` -- exactly the state at ignition and
near-exactly a vertical apogee. Below the declared `v_eps` threshold, `dtheta/dt` is held at
zero (the RHS must never raise on out-of-domain input, §10) rather than evaluated -- this is the
one real numerical trap in M1.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import numpy as np

from rocket_physics.dynamics.forces import net_axial_force
from rocket_physics.errors import ModelError
from rocket_physics.numerics.integrator import RHS
from rocket_physics.types.state import State

#: Below this speed (m/s), `dtheta/dt` is held at zero rather than evaluated -- `-g*cos(theta)/V`
#: is singular at `V = 0` (§5.4.1). Not a tunable buried in config: a caller with a different
#: requirement passes its own `v_eps` to `make_point_mass_rhs`.
DEFAULT_V_EPS = 1e-6


def _scalar_field(y: np.ndarray, slices: dict[str, slice], name: str) -> np.ndarray:
    """`y[..., slices[name]]` squeezed to drop the width-1 trailing axis -- every point-layout
    field is a scalar (width 1), the same convention `Trajectory._scalar_field` uses."""
    return y[..., slices[name]].squeeze(-1)


#: Every model-output callable `make_point_mass_rhs` takes may return either a plain scalar or
#: an ndarray (numpy broadcasts a scalar against the ensemble axis for free, and the trivial
#: test adapters in `models/*/constant.py`/`zero.py` do exactly that) -- `np.asarray(...)`
#: inside `rhs` normalises either shape before use.
ModelOutput = np.ndarray | float


def make_point_mass_rhs(
    layout: State,
    *,
    gravity_magnitude: Callable[[np.ndarray], np.ndarray],
    thrust: Callable[[float], ModelOutput],
    drag: Callable[[float, np.ndarray], ModelOutput],
    mass_flow_rate: Callable[[Any], ModelOutput],
    v_eps: float = DEFAULT_V_EPS,
) -> RHS:
    """Build the `Integrator`-shaped `RHS` closure for `layout` (must be the `"point"` kind,
    §5.4.1). `gravity_magnitude(altitude)`, `thrust(t)`, `drag(t, V)` and `mass_flow_rate(t)` are
    the model outputs this module assembles -- force assembly itself (`T - D`) is
    `dynamics/forces.py`'s `net_axial_force`."""
    if layout.kind != "point":
        raise ModelError(
            f"make_point_mass_rhs: layout.kind must be 'point' (§5.4.1), got {layout.kind!r}"
        )
    d = layout.d
    assert d is not None  # guaranteed by point_state() whenever layout.kind == "point"
    slices = layout.slices

    def rhs(t: float, y: np.ndarray) -> np.ndarray:
        h = _scalar_field(y, slices, "h")
        v = _scalar_field(y, slices, "V")
        mass = _scalar_field(y, slices, "mass")
        theta = np.full_like(v, np.pi / 2) if d == 1 else _scalar_field(y, slices, "theta")

        g = np.asarray(gravity_magnitude(h))
        axial = net_axial_force(np.asarray(thrust(t)), np.asarray(drag(t, v)))

        dstate = np.zeros_like(y)
        dstate[..., slices["V"]] = (axial / mass - g * np.sin(theta))[..., np.newaxis]
        dstate[..., slices["h"]] = (v * np.sin(theta))[..., np.newaxis]
        dstate[..., slices["mass"]] = (-np.asarray(mass_flow_rate(t)))[..., np.newaxis]

        if d >= 2:
            below_v_eps = np.abs(v) < v_eps
            v_safe = np.where(below_v_eps, v_eps, v)  # avoids a division by ~0 in the unused
            # branch below -- np.where evaluates both branches eagerly.
            theta_dot = np.where(below_v_eps, 0.0, -g * np.cos(theta) / v_safe)
            dstate[..., slices["theta"]] = theta_dot[..., np.newaxis]

            psi = _scalar_field(y, slices, "psi") if d == 3 else np.zeros_like(v)
            dstate[..., slices["x"]] = (v * np.cos(theta) * np.cos(psi))[..., np.newaxis]

        if d == 3:
            dstate[..., slices["y"]] = (v * np.cos(theta) * np.sin(psi))[..., np.newaxis]
            # dpsi/dt = 0 (no side force -> heading constant, §5.4.1) -- already zero from
            # np.zeros_like(y) above; no assignment needed.

        return dstate

    return rhs
