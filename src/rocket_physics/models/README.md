# Models

Model <-> LaTeX index table (§8.1 of `dev/docs/architecture-stage1.md`: naming is 1:1). Each
code package below is checked against its LaTeX counterpart by `tools/check_model_docs.py`
(RP-007); the `docs/models/*.tex` files themselves land with that same ticket.

| Family | Code | LaTeX | Tests | Trivial test adapter (this ticket) |
|---|---|---|---|---|
| Atmosphere | `models/atmosphere/` | `docs/models/atmosphere.tex` | `tests/unit/models/test_atmosphere_constant.py` | `constant.py` (constant density) |
| Gravity | `models/gravity/` | `docs/models/gravity.tex` | `tests/unit/models/test_gravity_constant.py` | `constant.py` (constant magnitude) |
| Aerodynamics | `models/aerodynamics/` | `docs/models/aerodynamics.tex` | — | none yet (M1 is zero-lift by construction, §5.4.1) |
| Thrust | `models/thrust/` | `docs/models/thrust.tex` | `tests/unit/models/test_thrust_constant.py` | `constant.py` (constant thrust) |
| Mass | `models/mass/` | `docs/models/mass.tex` | — | none yet |
| Wind | `models/wind/` | `docs/models/wind.tex` | `tests/unit/models/test_wind_zero.py` | `zero.py` (no wind) |
| Actuation | `models/actuation/` | `docs/models/actuation.tex` | — | none yet |
| Sensors | `models/sensors/` | `docs/models/sensors.tex` | — | none yet |

Every family has a `typing.Protocol` in `protocols.py` (Seam 3, §4.2) regardless of whether an
adapter exists for it yet. `registry.py` is the `family -> {name -> ModelInfo}` catalogue:
`register_builtin_adapters()` populates it with exactly the four trivial adapters above —
nothing is auto-discovered by scanning the filesystem (§6.2).

Mass and aerodynamics have a protocol but no adapter in this round even though M1 (RP-008) needs
mass depletion and drag: a "trivial/constant" shape does not fit either (a constant mass model
would mean no burn at all; a constant aero model would need to decide a drag coefficient this
ticket has no basis for). Building `mass/linear_burn.py` and whatever M1's aerodynamics needs is
RP-008's own call to make when it gets there — flagged in the RP-006 report as a boundary this
ticket could not resolve on its own.
