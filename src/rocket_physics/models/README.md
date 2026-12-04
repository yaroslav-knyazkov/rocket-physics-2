# Models

Model <-> LaTeX index table (§8.1 of `dev/docs/architecture-stage1.md`: naming is 1:1). Each
code package below is checked against its LaTeX counterpart by `tools/check_model_docs.py`
(RP-007); the `dev/docs/latex/models/*.tex` files themselves land with that same ticket.

| Family | Code | LaTeX | Tests | Trivial test adapter (this ticket) |
|---|---|---|---|---|
| Atmosphere | `models/atmosphere/` | `dev/docs/latex/models/atmosphere.tex` | `tests/unit/models/test_atmosphere_constant.py` | `constant.py` (constant density) |
| Gravity | `models/gravity/` | `dev/docs/latex/models/gravity.tex` | `tests/unit/models/test_gravity_constant.py`, `tests/unit/models/test_gravity_flat_earth_direction.py`, `tests/unit/models/test_gravity_composite.py` | `constant.py` (`ConstantGravityMagnitude`, constant magnitude), `flat_earth_direction.py` (`FlatEarthDirection`, fixed `-e_up`), `composite.py` (`CompositeGravity`, delegates both) |
| Aerodynamics | `models/aerodynamics/` | `dev/docs/latex/models/aerodynamics.tex` | — | none yet (M1 is zero-lift by construction, §5.4.1) |
| Thrust | `models/thrust/` | `dev/docs/latex/models/thrust.tex` | `tests/unit/models/test_thrust_constant.py` | `constant.py` (constant thrust) |
| Mass | `models/mass/` | `dev/docs/latex/models/mass.tex` | `tests/unit/models/test_mass_linear_burn.py` | `linear_burn.py` (constant flow rate for the burn duration, RP-008) -- **not** in `register_builtin_adapters` (see below) |
| Wind | `models/wind/` | `dev/docs/latex/models/wind.tex` | `tests/unit/models/test_wind_zero.py` | `zero.py` (no wind) |
| Actuation | `models/actuation/` | `dev/docs/latex/models/actuation.tex` | — | none yet |
| Sensors | `models/sensors/` | `dev/docs/latex/models/sensors.tex` | — | none yet |

Every family has a `typing.Protocol` in `protocols.py` (Seam 3, §4.2) regardless of whether an
adapter exists for it yet. Gravity has two protocols, `GravityMagnitudeModel` and
`GravityDirectionModel` (§17) — composed by the caller via `gravity/composite.py::
CompositeGravity`, never registered as a combined family of its own. `registry.py` is the
`family -> {name -> ModelInfo}` catalogue: `register_builtin_adapters()` populates it with
exactly the five trivial adapters above (gravity counted as two, `gravity_magnitude` and
`gravity_direction`) — nothing is auto-discovered by scanning the filesystem (§6.2).

Mass and aerodynamics had a protocol but no adapter after RP-006, even though M1 (RP-008) needs
mass depletion and drag: a "trivial/constant" shape did not fit either (a constant mass model
would mean no burn at all; a constant aero model would need to decide a drag coefficient that
round had no basis for). RP-008 resolved the mass half by building `mass/linear_burn.py` — not
registered in `register_builtin_adapters` (that function's own test locks it to exactly the five
original trivial entries), since `Motor` has no `ModelSelection` field for the mass family either
(`simulations/flight.py` builds the adapter directly from `Motor.propellant_mass`/`burn_time`,
the same way it reads thrust directly from `Motor.thrust_curve`). Aerodynamics is still
unresolved: M1's own acceptance tests only ever exercise `D=0`, so RP-008 left drag hard-coded
to zero in `simulations/flight.py` rather than inventing a drag coefficient with no basis —
`register_model` (`api.py`, §6.2) is how a real aero adapter plugs in once one exists.
