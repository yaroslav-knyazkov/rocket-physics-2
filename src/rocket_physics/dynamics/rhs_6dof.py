"""`dynamics/rhs_6dof.py` -- L2: M3 (full 6-DOF rigid body) stub (§16).

DEFERRED per architecture-stage1.md §9 D7 (reaffirmed 2026-12-04): no equations of motion exist
yet. This module exists so `dynamics/select.py::resolve_dynamics`'s factories are interchangeable
at the call site -- it is not a partial implementation; the entire body, after the layout-kind
guard, is an unconditional raise. Do not add partial M3 physics here.
"""

from __future__ import annotations

from typing import Any

from rocket_physics.errors import ModelError
from rocket_physics.numerics.integrator import RHS
from rocket_physics.types.state import State


def make_6dof_rhs(layout: State, **_: Any) -> RHS:
    """Always raises `ModelError` -- M3 is not implemented yet. Takes the same keyword shape
    `make_point_mass_rhs` does (model-output callables) purely so `resolve_dynamics`'s factories
    are interchangeable at the call site; the keywords are never used before the raise."""
    if layout.kind != "6dof":
        raise ModelError(f"make_6dof_rhs: layout.kind must be '6dof', got {layout.kind!r}")
    raise ModelError(
        "dynamics='6dof' (M3) is not implemented yet -- deferred per architecture-stage1.md "
        "§9 D7. Ask for M3 explicitly once M1 is built and validated."
    )
