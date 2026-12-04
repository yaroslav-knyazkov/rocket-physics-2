"""`dynamics/select.py` -- L2: the DOF-switch dispatcher (§16). Maps `Scenario.dynamics`
("point"/"planar"/"6dof") to a `(layout, rhs_factory)` pair.

Closes a gap found while designing this addendum, not a design choice:
`simulations/flight.py::run_flight_from_scenario` used to always call `point_state(d=d)` +
`make_point_mass_rhs(...)` regardless of what `scenario.dynamics` declared -- a `Scenario` with
`dynamics="planar"` silently ran M1 physics. `resolve_dynamics` is the single place that reads
`dynamics` and picks the right layout/factory pair; `"planar"`/`"6dof"` resolve to a factory that
raises `ModelError` immediately when *called* (not when `resolve_dynamics` itself is invoked) --
see `rhs_planar.py`/`rhs_6dof.py`.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from rocket_physics.dynamics.rhs_6dof import make_6dof_rhs
from rocket_physics.dynamics.rhs_planar import make_planar_rhs
from rocket_physics.dynamics.rhs_point import make_point_mass_rhs
from rocket_physics.errors import ModelError
from rocket_physics.numerics.integrator import RHS
from rocket_physics.types.state import State, planar_state, point_state, sixdof_state

#: Not a new seam -- a name for the shape `make_point_mass_rhs` (and now `make_planar_rhs`/
#: `make_6dof_rhs`) already have: `(layout, **model_output_callables) -> RHS`.
type RHSFactory = Callable[..., RHS]


def resolve_dynamics(
    dynamics: Literal["point", "planar", "6dof"],
    *,
    d: int,
) -> tuple[State, RHSFactory]:
    """Maps `Scenario.dynamics` -> `(layout, rhs_factory)` (§16). `d` is the spatial dimension,
    point-layout only -- ignored for `"planar"`/`"6dof"`, whose layout builders
    (`planar_state`/`sixdof_state`) take no such parameter."""
    if dynamics == "point":
        return point_state(d=d), make_point_mass_rhs
    if dynamics == "planar":
        return planar_state(), make_planar_rhs
    if dynamics == "6dof":
        return sixdof_state(), make_6dof_rhs
    raise ModelError(f"resolve_dynamics: unknown dynamics {dynamics!r}")
