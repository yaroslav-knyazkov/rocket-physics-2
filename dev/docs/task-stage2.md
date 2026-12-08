# Tickets — Stage 2: Rocket rename, gravity direction, DOF-switch scaffold, aerodynamics scaffold

**Status: READY TO IMPLEMENT.** All three architectural forks in `architecture-stage2.md` §22
(D1 rename, D2 gravity schema, D3 Barrowman placement) are resolved by the user (2026-12-04). Start
at **RP-013**.

## Кратко (RU)

- Разбивка стадии 2 на тикеты для `developer`. Все три развилки §22 разрешены: D1 — переименование
  `Vehicle`→`Rocket`; D2 — composite `{magnitude, direction}` на `Environment.gravity`; D3 —
  `models/aerodynamics/barrowman.py`, чистая незарегистрированная функция.
- Четыре тикета, строго по порядку зависимостей: **RP-013** (переименование + поле `d_ref`, в
  одиночку первым — трогает файлы, которые нужны всем остальным) → **RP-014** (гравитация:
  величина × направление, схема `Environment.gravity`, обновление реестра) → **RP-015** и
  **RP-016** параллельно (RP-015 — диспетчер DOF/заглушки M2/M3; RP-016 — аэродинамика:
  `linearized`/`tabulated`/`barrowman`). RP-015 и RP-016 не пересекаются по файлам.
- **Из M2/M3 — только заглушки, которые падают с понятной ошибкой.** Никакой физики `planar`/`6dof`
  не пишется (D7 архитектуры-стадии-1 подтверждён пользователем повторно). Аэродинамика не
  подключается к `rhs_point.py`/`forces.py` — M1 остаётся безлобовым по построению.
- Каждый тикет называет: какие существующие тесты он обязан обновить (не только написать новые),
  и что именно считается "зелёным" (`uv run pytest`, `tools/check_model_docs.py`, полный набор).

---

## Ground rules carried over (unchanged from stage 1)

Full text: `task-stage1.md`'s "Ground rules for every ticket" — TDD first, no shell, purity
(Seam 4), ensemble axis from day one, SI units inside the core, `src/` must not know "fx27", no
inline tolerances, named spec slice only (`Grep -n` the anchor in `architecture-stage2.md`, then
`Read` with `offset`/`limit`). Nothing in this stage relaxes any of them.

Two additions specific to this stage:

9. **Every ticket that touches `models/registry.py`'s `register_builtin_adapters` must update
   `tests/unit/models/test_registry.py::test_register_builtin_adapters_populates_exactly_the_*_
   trivial_ones` to the new exact count and entry set — a ticket that leaves this test asserting
   the old count is incomplete, not "someone else's problem".**
10. **A deferred branch (`planar`/`6dof`) must raise `ModelError`, never silently run `point`
    physics under another layout's name.** Every ticket touching `dynamics/select.py` or the two
    stub RHS files needs a test asserting this explicitly (`architecture-stage2.md` §16).

| Thing | Value |
|---|---|
| Repo root | `D:/Projects - Ongoing/rocket-physics-2` (work in the assigned worktree) |
| Spec for this stage | `dev/docs/architecture-stage2.md` — cite by section (§15-§23), do not read whole |
| Spec for stage 1 (unchanged conventions) | `dev/docs/architecture-stage1.md` — cite by section |

---

## Execution order

| Wave | Tickets | Notes |
|---|---|---|
| 1 | **RP-013** | Alone. Renames `Vehicle`->`Rocket` across `config/`, `simulations/flight.py` and every test/fixture that names it — every later ticket's diff assumes this has already landed. |
| 2 | **RP-014** | Alone, after RP-013. Breaking schema change (`Environment.gravity`) plus a `simulations/flight.py` edit in the same function RP-015 will also touch — sequenced to avoid a merge conflict, not because RP-015 needs gravity's *output*. |
| 3 | **RP-015, RP-016** | Parallel. Disjoint file sets: RP-015 -> `dynamics/select.py` (new), `dynamics/rhs_planar.py` (new), `dynamics/rhs_6dof.py` (new), `simulations/flight.py` (the dynamics-dispatch line only); RP-016 -> `models/aerodynamics/*.py` (new), `models/registry.py` + its test (additive aero entries), `models/README.md`. Neither touches the other's files. |

**Scope ends at RP-016.** Four tickets: RP-013 -> RP-014 -> {RP-015, RP-016}. Nothing from M2/M3
physics, nothing from `architecture-stage1.md`'s deferred RP-009/RP-010/RP-011/RP-012 is in scope.

Done when: `uv sync` / `ruff check` / `ruff format --check` / `pytest` (default marker set) are all
green; `tools/check_model_docs.py` (or its pytest wrapper) still passes; the layering + no-shell +
no-"fx27"-in-`src/` tests still pass; every existing test listed under each ticket's "existing
tests to update" passes under its updated name/content, not just the new tests. Then stop and
report — the user decides what comes next (M2, fx27 integration, or something else).

---

### [RP-013] Rename `Vehicle` -> `Rocket`; add `reference_diameter`
- **Module/boundaries:** `src/rocket_physics/config/vehicle.py` (delete, moves to `rocket.py`), `src/rocket_physics/config/rocket.py` (new), `src/rocket_physics/config/scenario.py`, `src/rocket_physics/config/selection.py` (docstring only), `src/rocket_physics/config/dispersion.py` (docstring only), `src/rocket_physics/simulations/flight.py`, `tests/unit/config/test_vehicle.py` (delete, moves to `test_rocket.py`), `tests/unit/config/test_scenario.py` (docstring only), `tests/unit/config/test_dispersion.py`, `tests/unit/types/test_simulation_result.py`, `tests/data/demo_rocket.toml`
- **Assignee:** developer
- **depends_on:** []
- **parallel_safe:** false *(touches `scenario.py` and `flight.py`, which every later ticket in this stage also touches — run it alone, first)*
- **Spec slice:** `architecture-stage2.md` §15 (full section, including "Rename blast radius"), §21's `D1` rows, §22 D1 (resolution + original comparison table)

**What changes, file by file** (this is the full list — §15's "Rename blast radius" subsection is
the same list with the *why* attached; read that section if any line below is unclear, don't
re-derive it):

1. `git mv src/rocket_physics/config/vehicle.py src/rocket_physics/config/rocket.py`. Rename class
   `Vehicle` -> `Rocket`. Update the module docstring's first line ("`Rocket` (§5.1): dry mass,
   geometry and the aerodynamics model selection — renamed from `Vehicle` 2026-12-04, the user's
   own vocabulary, `architecture-stage2.md` §15/§22 D1."). **Also add the new field this ticket
   bundles in** (independent of the rename, but same file): `reference_diameter: float =
   pydantic.Field(gt=0.0)` (§18's "Reference geometry gap" — d_ref, distinct from `length`).
2. `config/scenario.py`: `from rocket_physics.config.vehicle import Vehicle` ->
   `from rocket_physics.config.rocket import Rocket`; field `vehicle: Vehicle` -> `rocket: Rocket`.
   Update the module docstring's first line ("`vehicle`, `motor`, `site`, ..." -> "`rocket`,
   `motor`, `site`, ...").
3. `config/selection.py`: `AeroSelection`'s docstring, "Used by `vehicle.py`'s `aero` field" ->
   "Used by `rocket.py`'s `aero` field".
4. `config/dispersion.py`: docstring's dotted-path example, `{"vehicle.dry_mass": ...}` ->
   `{"rocket.dry_mass": ...}`. This is an example string only (`Dispersion.fields` keys are not
   schema-validated against real paths) — update for consistency, not because anything breaks if
   you don't.
5. `simulations/flight.py`: `y0[:, layout.slices["mass"]] = scenario.vehicle.dry_mass +
   scenario.motor.propellant_mass` -> `scenario.rocket.dry_mass + ...`. Update the module
   docstring's `Vehicle.dry_mass`/`Vehicle.aero` references to `Rocket.dry_mass`/`Rocket.aero`.
6. `git mv tests/unit/config/test_vehicle.py tests/unit/config/test_rocket.py`. Update the import,
   `Vehicle` -> `Rocket` everywhere, `_make_vehicle()` -> `_make_rocket()`, and add
   `"reference_diameter": 0.15` (or similarly plausible) to the fixture dict the new field needs
   to validate. Test names (`test_a_well_formed_vehicle_validates` etc.) may keep "vehicle" in
   their own *name* or be renamed to "rocket" — your call, not load-bearing either way; renaming
   for consistency is preferred.
7. `tests/unit/config/test_scenario.py`: docstring line 1 only ("vehicle, motor, ..." -> "rocket,
   motor, ..."). No functional change — it loads `demo_rocket.toml` by path and validates it
   against whatever `Scenario`'s current field names are; it becomes correct automatically once
   steps 2 and 8 land together.
8. `tests/data/demo_rocket.toml`: `[vehicle]` -> `[rocket]`, `[vehicle.aero]` -> `[rocket.aero]`.
   **Load-bearing, not cosmetic** — this is what makes step 7's test pass. Also add
   `reference_diameter = 0.05` (or similarly plausible for the fixture's `reference_area = 0.02`)
   under `[rocket]`.
9. `tests/unit/config/test_dispersion.py`: string literal keys `"vehicle.dry_mass"` ->
   `"rocket.dry_mass"` (both pass either way — `Dispersion` doesn't validate the path against a
   real schema — but keep the fixture consistent with the renamed field).
10. `tests/unit/types/test_simulation_result.py`: `config_echo={"vehicle": {"dry_mass": 1.0}}` ->
    `{"rocket": {"dry_mass": 1.0}}` (same reasoning — `config_echo` is a free-form dict in this
    test, not validated against `Scenario`).

**What does NOT change:** `tests/unit/dynamics/test_frames.py` and any other file whose only hits
for "vehicle" are generic English prose about the physical object, not the class/field name
(§15's "Rename blast radius" lists these explicitly — don't touch them). `architecture-stage1.md`
and `dev/docs/qa-report-stage1.md` are **not edited** by this ticket (architect's call, §21) — do
not "fix" their now-stale `Vehicle`/`vehicle.py` references.

**Done when:** `uv run pytest tests/unit/config/ tests/unit/types/test_simulation_result.py
tests/unit/simulations/test_flight.py -q` is green; `rg "\bVehicle\b|vehicle\.py" src/ tests/`
(or your project's `Grep` tool) returns **zero** hits outside generic-English-prose files
(`dynamics/*.py`'s own docstrings); `ruff check` is clean; the full default-marker suite is green.

---

### [RP-014] Gravity: magnitude × direction, `Environment.gravity` schema change
- **Module/boundaries:** `src/rocket_physics/models/protocols.py`, `src/rocket_physics/models/gravity/constant.py`, `src/rocket_physics/models/gravity/flat_earth_direction.py` (new), `src/rocket_physics/models/gravity/composite.py` (new), `src/rocket_physics/config/selection.py`, `src/rocket_physics/config/environment.py`, `src/rocket_physics/models/registry.py`, `src/rocket_physics/simulations/flight.py`, `src/rocket_physics/models/README.md`, `tests/unit/models/test_gravity_constant.py`, `tests/unit/models/test_gravity_flat_earth_direction.py` (new), `tests/unit/models/test_gravity_composite.py` (new), `tests/unit/models/test_registry.py`, `tests/unit/config/test_environment.py` (if it exists — check; create if the family needs its own test), `tests/data/demo_rocket.toml`, `tests/unit/simulations/test_flight.py` (verify only, see below)
- **Assignee:** developer
- **depends_on:** [RP-013]
- **parallel_safe:** false *(breaking schema change; also edits `simulations/flight.py`'s `run_flight_from_scenario` in the same function RP-015 touches — land this first so RP-015's diff is against the final shape)*
- **Spec slice:** `architecture-stage2.md` §17 (full section), §21's `D2`-tagged rows, §22 D2 (resolution: option A)

**Protocol split** (`models/protocols.py`):
```python
@runtime_checkable
class GravityMagnitudeModel(Protocol):   # renamed from today's GravityModel, same one method
    def magnitude(self, altitude: np.ndarray) -> np.ndarray: ...

@runtime_checkable
class GravityDirectionModel(Protocol):   # new
    def direction(self, position: np.ndarray) -> np.ndarray: ...
```
Keep the existing module-level docstring's judgment-call framing; add one line noting `position`'s
shape/frame is deliberately unspecified until a non-flat-Earth adapter needs to fix it (§17).

**Adapters:**
- `models/gravity/constant.py`: rename `ConstantGravity` -> `ConstantGravityMagnitude`,
  `ConstantGravityConfig` stays (or rename to `ConstantGravityMagnitudeConfig` for symmetry — your
  call, keep it consistent with whatever `models/gravity/flat_earth_direction.py` does). File
  itself is **not** renamed, only the class(es) inside it.
- `models/gravity/flat_earth_direction.py` (new): `FlatEarthDirection` /
  `FlatEarthDirectionConfig` (likely empty config, same shape as `ZeroWindConfig`). `direction`
  returns the fixed unit vector `-e_up`, ignoring its `position` argument entirely (gravity.tex
  line 65-69 — genuinely position-independent).
- `models/gravity/composite.py` (new): `CompositeGravity(magnitude: GravityMagnitudeModel,
  direction: GravityDirectionModel)` exposing both `.magnitude(altitude)` and
  `.direction(position)` by delegation (§17's sketch).

**Schema (`config/selection.py`, `config/environment.py`):** `GravitySelection` stops being a flat
`ModelSelection` subclass and becomes:
```python
class GravitySelection(ConfigModel):
    magnitude: ModelSelection   # family fixed "gravity_magnitude" — give it its own small subclass
    direction: ModelSelection   # family fixed "gravity_direction" — likewise
```
(Name the two sub-selection subclasses however reads best — e.g. `GravityMagnitudeSelection`,
`GravityDirectionSelection` — but each must fix its `family` literal the same way
`AtmosphereSelection`/`WindSelection` already do, so the "unknown model name" validator in
`config/selection.py::ModelSelection._check_known_name` keeps working unchanged.)
`Environment.gravity: GravitySelection` field itself is unchanged in name, only in shape.

**Registry (`models/registry.py::register_builtin_adapters`):** remove the single
`("gravity", "constant")` registration; add `("gravity_magnitude", "constant")` ->
`ConstantGravityMagnitude` and `("gravity_direction", "flat-earth")` -> `FlatEarthDirection`. Do
**not** register a combined "gravity" family entry — `CompositeGravity` is assembled by the
*caller* (`simulations/flight.py`, see below), not stored in the registry as its own entry.

**Call site (`simulations/flight.py::run_flight_from_scenario`):**
```python
# before:
gravity_entry = registry.get("gravity", scenario.environment.gravity.name)
gravity_adapter = gravity_entry.factory(gravity_entry.config_model(**scenario.environment.gravity.params))
# after:
magnitude_entry = registry.get("gravity_magnitude", scenario.environment.gravity.magnitude.name)
magnitude_adapter = magnitude_entry.factory(
    magnitude_entry.config_model(**scenario.environment.gravity.magnitude.params)
)
direction_entry = registry.get("gravity_direction", scenario.environment.gravity.direction.name)
direction_adapter = direction_entry.factory(
    direction_entry.config_model(**scenario.environment.gravity.direction.params)
)
gravity_adapter = CompositeGravity(magnitude_adapter, direction_adapter)
```
`run_flight`'s own call to `gravity_adapter.magnitude` (M1's only consumer, §17) is **unchanged** —
`CompositeGravity` exposes the same `.magnitude` method `run_flight` already calls. Do not call
`.direction` anywhere in this ticket — there is no M1 consumer for it (§17/§19).

**Fixture (`tests/data/demo_rocket.toml`):**
```toml
# before:
[environment.gravity]
name = "constant"
params = { magnitude_m_s2 = 9.80665 }
# after:
[environment.gravity.magnitude]
name = "constant"
params = { magnitude_m_s2 = 9.80665 }

[environment.gravity.direction]
name = "flat-earth"
```

**Existing tests to update (not optional — these currently assert the old shape):**
- `tests/unit/models/test_gravity_constant.py`: import/class renames (`ConstantGravity` ->
  `ConstantGravityMagnitude`, `GravityModel` -> `GravityMagnitudeModel`); the three existing tests'
  assertions are otherwise unchanged (magnitude behaviour is identical).
- `tests/unit/models/test_registry.py`:
  `test_register_builtin_adapters_populates_exactly_the_four_trivial_ones` -> rename to
  `..._the_five_trivial_ones` (4 -> 5: atmosphere, wind, thrust, gravity_magnitude,
  gravity_direction) and update the expected `by_family_and_name` set accordingly;
  `test_register_builtin_adapters_entries_build_a_working_adapter_from_their_config_model` ->
  `registry.get("gravity", "constant")` becomes `registry.get("gravity_magnitude", "constant")`.
- `tests/unit/simulations/test_flight.py`: no code change expected (it goes through
  `run_flight_from_scenario` + the TOML fixture, both of which already carry the new shape after
  this ticket) — **run it and confirm it is still green**; if anything fails, the mismatch is
  between this ticket's fixture/call-site edit and something not listed above — fix the list, not
  the test.
- `models/README.md`: update the Gravity row to mention the magnitude/direction split and both new
  adapter files.

**New tests to add:** `tests/unit/models/test_gravity_flat_earth_direction.py` (protocol
conformance + "direction is independent of position" property test, mirroring
`test_wind_zero.py`'s shape) and `tests/unit/models/test_gravity_composite.py` (delegates both
methods correctly; `isinstance` checks against both protocols are *not* expected to hold for
`CompositeGravity` itself unless you implement both dunder methods — document whichever choice you
make).

**Done when:** `uv run pytest tests/unit/models/ tests/unit/config/ tests/unit/simulations/
test_flight.py -q` is green, including every renamed/updated test above; `ruff check` clean; full
default-marker suite green.

---

### [RP-015] DOF-switch dispatcher (`dynamics/select.py`); M2/M3 stub RHS modules
- **Module/boundaries:** `src/rocket_physics/dynamics/select.py` (new), `src/rocket_physics/dynamics/rhs_planar.py` (new), `src/rocket_physics/dynamics/rhs_6dof.py` (new), `src/rocket_physics/dynamics/__init__.py` (docstring), `src/rocket_physics/simulations/flight.py`, `tests/unit/dynamics/test_select.py` (new), `tests/unit/dynamics/test_rhs_planar.py` (new), `tests/unit/dynamics/test_rhs_6dof.py` (new), `tests/unit/simulations/test_flight.py` (add tests only, do not remove existing ones)
- **Assignee:** developer
- **depends_on:** [RP-013, RP-014]
- **parallel_safe:** true *(disjoint from RP-016's files: RP-016 never touches `dynamics/` or `simulations/flight.py`)*
- **Spec slice:** `architecture-stage2.md` §16 (full section), §21's dynamics-dispatcher rows

**`dynamics/select.py` (new):**
```python
def resolve_dynamics(
    dynamics: Literal["point", "planar", "6dof"],
    *,
    d: int,
) -> tuple[State, RHSFactory]:
    ...
```
maps `"point"` -> `(point_state(d=d), make_point_mass_rhs)` (today's existing function, imported
from `rhs_point.py`, unchanged); `"planar"` -> `(planar_state(), make_planar_rhs)`; `"6dof"` ->
`(sixdof_state(), make_6dof_rhs)`. `RHSFactory` is just a type alias for whatever
`make_point_mass_rhs`'s own signature shape already is (`Callable[..., RHS]`) — not a new seam, a
name for an existing one, so `rhs_planar.py`/`rhs_6dof.py` can match it.

**`dynamics/rhs_planar.py` (new):**
```python
def make_planar_rhs(layout: State, **_: Any) -> RHS:
    if layout.kind != "planar":
        raise ModelError(f"make_planar_rhs: layout.kind must be 'planar', got {layout.kind!r}")
    raise ModelError(
        "dynamics='planar' (M2) is not implemented yet -- deferred per architecture-stage1.md "
        "§9 D7. Ask for M2 explicitly once M1 is built and validated."
    )
```
`dynamics/rhs_6dof.py`: same pattern, `make_6dof_rhs`, `layout.kind != "6dof"`, message says "M3"
and "§9 D7". **Do not implement any M2/M3 physics** — the entire body of each function, after the
`layout.kind` guard, is the `raise`. No partial equations, no "just the translational part", no
TODO physics — the unconditional raise is the whole point (architecture-stage2.md §16's "explicit
stub files, not silent fallthrough").

**`simulations/flight.py::run_flight_from_scenario`:** the line
`layout = point_state(d=d)` becomes `layout, rhs_factory = resolve_dynamics(scenario.dynamics,
d=d)`, and the later `rhs = make_point_mass_rhs(layout, ...)` inside `run_flight` — actually check
current call chain: `run_flight` itself calls `make_point_mass_rhs` internally today
(`dynamics/rhs_point.py`'s factory is hardcoded inside `run_flight`, not passed in by
`run_flight_from_scenario`). You will need to either (a) have `run_flight_from_scenario` pass the
resolved `rhs_factory` down into `run_flight` as a new parameter (replacing its hardcoded
`make_point_mass_rhs` call), or (b) have `run_flight_from_scenario` call `resolve_dynamics` and
then call `rhs_factory(...)` itself, assemble the `RHS` directly, and hand `run_flight` an
already-built `rhs` instead of the model-output callables it takes today. **Read
`simulations/flight.py` in full before choosing** — both are legitimate, pick whichever requires
touching fewer of `run_flight`'s existing parameters, and document the choice in `run_flight`'s own
docstring (its "judgment calls" list already has this shape, follow the existing convention rather
than inventing a new comment style).

**Existing behaviour that must not change:** every existing `test_flight.py` test that calls
`run_flight_from_scenario(..., d=...)` without setting `dynamics` relies on
`demo_rocket.toml`'s `dynamics = "point"` and must keep passing unchanged — this ticket is a
refactor of *how* the point branch gets selected, not a behaviour change for the point branch
itself.

**New tests required (this is the point of the ticket, not optional extras):**
- `resolve_dynamics("point", d=3)` returns a layout with `kind == "point"` and a factory that,
  when called with point RHS's existing kwargs, behaves identically to calling
  `make_point_mass_rhs` directly (equality or a shared fixture, your call).
- `resolve_dynamics("planar", d=3)` / `"6dof"` return a factory that raises `ModelError` when
  *called* (not when `resolve_dynamics` itself is invoked — `resolve_dynamics` returning the
  factory must not itself raise; only invoking the factory raises, since `layout.kind` is checked
  inside the stub function, not before).
- `make_planar_rhs`/`make_6dof_rhs` each raise `ModelError` unconditionally, and each raises a
  *different* `ModelError` (wrong-kind guard) if handed the wrong-kind layout by mistake.
- A new `test_flight.py` test: build a `Scenario` from the demo fixture with
  `data["dynamics"] = "planar"`, call `run_flight_from_scenario`, assert it raises `ModelError`
  rather than silently returning a `SimulationResult` built from point-mass physics. This is the
  regression test for the bug this ticket fixes (architecture-stage2.md §16's "Gap found while
  reading the current code").

**Done when:** `uv run pytest tests/unit/dynamics/ tests/unit/simulations/test_flight.py -q` is
green, including the new "dynamics='planar' raises" regression test; `ruff check` clean; full
default-marker suite green.

---

### [RP-016] Aerodynamics scaffold: `linearized`, `tabulated`, `barrowman` (unwired)
- **Module/boundaries:** `src/rocket_physics/models/aerodynamics/linearized.py` (new), `src/rocket_physics/models/aerodynamics/tabulated.py` (new), `src/rocket_physics/models/aerodynamics/barrowman.py` (new), `src/rocket_physics/models/registry.py`, `src/rocket_physics/models/README.md`, `tests/unit/models/test_aerodynamics_linearized.py` (new), `tests/unit/models/test_aerodynamics_tabulated.py` (new), `tests/unit/models/test_aerodynamics_barrowman.py` (new), `tests/unit/models/test_registry.py`
- **Assignee:** developer
- **depends_on:** [RP-013, RP-014]
- **parallel_safe:** true *(disjoint from RP-015's files — never touches `dynamics/` or `simulations/flight.py`; depends on RP-014 only to avoid a second ticket racing it to the same lines of `models/registry.py`/its test)*
- **Spec slice:** `architecture-stage2.md` §18 (full section), §21's aerodynamics rows, §22 D3 (resolution)

**`models/aerodynamics/linearized.py` (new) — the first real `AeroModel` adapter:**
```python
class LinearizedAeroConfig(pydantic.BaseModel):
    c_x0: float
    c_z_alpha: float

class LinearizedAero:
    def __init__(self, config: LinearizedAeroConfig) -> None: ...
    def coefficients(self, flow: FlowState, controls: ControlState) -> AeroCoefficients: ...
```
Implements `C_Z = c_z_alpha * flow.angle_of_attack`, `C_X = c_x0` (aerodynamics.tex lines 164-170).
Map onto `AeroCoefficients(drag, lift)` (`models/protocols.py`, **unchanged this ticket** — do not
add moment/x_cp fields, §18/§23 explicitly reject that for this stage): `drag` from the axial
coefficient, `lift` from the transverse one — pick the sign convention consistent with
`models/protocols.py`'s existing `AeroCoefficients` docstring (there isn't one yet beyond the field
names; add a one-line docstring to `LinearizedAero.coefficients` stating which of `C_X`/`C_Z` maps
to which of `drag`/`lift`, since nothing upstream reads this adapter yet to cross-check against).
`controls` is accepted but unused (nothing in this family is actuation-dependent yet).

**`models/aerodynamics/tabulated.py` (new) — shape-only scaffold, no interpolation logic:**
```python
class TabulatedAeroConfig(pydantic.BaseModel):
    mach: list[float]
    alpha_z: list[float] | None = None
    cx: list[float]
    cz: list[float] | None = None

class TabulatedAero:
    def __init__(self, config: TabulatedAeroConfig) -> None: ...
    def coefficients(self, flow: FlowState, controls: ControlState) -> AeroCoefficients: ...
```
`coefficients` may do the simplest thing that satisfies the protocol and has a test (e.g. nearest-
value or `np.interp` over `mach` only when `alpha_z is None`) — **do not** build a general N-
dimensional interpolator; `aerodynamics.tex` line 297 explicitly defers the interpolation scheme,
and `architecture-stage2.md` §18 says this stage designs the *shape* only. Document in the class
docstring that the interpolation behaviour is provisional/minimal and not yet validated against any
real data source (none exists yet, per `models/README.md`).

**`models/aerodynamics/barrowman.py` (new) — pure helper, NOT part of `AeroModel`'s protocol, NOT
registered in `models/registry.py` (§22 D3's resolution):**
```python
def barrowman_coefficients(geometry: Mapping[str, float]) -> dict[str, float]:
    """Rocket.geometry (nose/body/fin dict) -> {"c_z_alpha": ..., "x_cp": ...}."""
```
Implement the component build-up from `aerodynamics.tex` lines 237-268 (nose contributes exactly
`2`; conical transition `2*[(d2/d_ref)^2 - (d1/d_ref)^2]`; cylindrical sections contribute `0`; fin
set per the `K_fb` formula at lines 257-263) **to whatever extent `Vehicle.geometry`'s existing
indicative keys support** — `geometry` is a plain `dict[str, float]` with no fixed schema (§5.1),
so pick a small, documented set of keys this function expects (e.g. `nose_length`, `body_length`,
`fin_count`, and whatever else the formula needs that the current `demo_rocket.toml` fixture does
*not* yet have — add the missing keys to a **new, separate** test fixture dict in this ticket's own
test file; do not touch `demo_rocket.toml` for this, since M1 doesn't consume aero at all and the
existing fixture should stay minimal) and document the expected keys in the function's own
docstring. This is a **pure function test**, not an adapter-protocol test — it is never constructed
via the registry.

**Registry (`models/registry.py::register_builtin_adapters`):** add `("aerodynamics",
"linearized")` -> `LinearizedAero` and `("aerodynamics", "tabulated")` -> `TabulatedAero`. Do
**not** register `barrowman` — it has no `AeroModel`-shaped adapter class to register (§18/§22 D3).

**Existing test to update:** `tests/unit/models/test_registry.py`'s locked-count test (already
renamed/updated once by RP-014 to "five") becomes "seven" here — update the expected
`by_family_and_name` set to add `("aerodynamics", "linearized")` and `("aerodynamics",
"tabulated")`. **Coordinate the exact starting count with whatever RP-014 actually left it at** —
read the test file before editing it rather than assuming "five".

**What this ticket must NOT touch:** `dynamics/forces.py`, `dynamics/rhs_point.py`,
`simulations/flight.py`'s `drag=lambda t, v: 0.0` line. Confirmed by `architecture-stage2.md` §18:
M1 is zero-lift/zero-drag by construction; wiring any aero adapter into an RHS is M2's job. A
ticket that adds a drag term to `rhs_point.py` "while it's open" is out of scope and should be
reverted at review, not merged.

**`models/README.md`:** update the Aerodynamics row — it currently says "none yet (M1 is zero-lift
by construction)"; change to name `linearized.py`/`tabulated.py` and their test files, and add a
sentence noting `barrowman.py` is a pure helper, not a registered adapter, so a future reader
doesn't go looking for an `("aerodynamics", "barrowman")` registry entry that will never exist.

**Done when:** `uv run pytest tests/unit/models/ -q` is green, including the updated registry
count test; `ruff check` clean; full default-marker suite green; a quick manual check (or a test)
that `dynamics/forces.py` and `rhs_point.py` are byte-identical to their state before this ticket
(nothing in this ticket should touch them at all).
