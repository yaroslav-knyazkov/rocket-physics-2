"""L2 equations of motion: assembles models into one RHS per state layout (§5.4).

rhs_point.py (M1, in scope) lands in RP-008. rhs_planar.py/rhs_6dof.py (M2/M3) are deferred
stubs -- each raises `ModelError` unconditionally (§16). select.py::resolve_dynamics is the
single dispatcher from `Scenario.dynamics` to a `(layout, rhs_factory)` pair across all three."""
