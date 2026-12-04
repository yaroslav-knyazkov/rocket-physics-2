# Architecture — Stage 2 addendum: Rocket composite, DOF-switch scaffold, gravity direction, aerodynamics scaffold

## Кратко (RU)

- Это **добавление** к `architecture-stage1.md`, не новая архитектура: переиспользуем слои, швы
  и конвенции стадии 1 (§4.2, §5.1, §5.4, §6.2, §7) и ссылаемся на них по номеру, а не повторяем.
- "Rocket" пользователя уже совпадает с тем, что было `Vehicle` (`config/vehicle.py`): масса, аэро,
  без мотора (мотор — сосед в `Scenario`, уже так). **Решено (2026-12-04): переименовать** в
  `Rocket`/`config/rocket.py` — пользователь выбрал переименование вместо рекомендации "оставить
  имя". Весь радиус переименования (код, тесты, фикстура, устаревшие упоминания в
  `architecture-stage1.md`/`qa-report-stage1.md`) расписан в §15/§21/§22 D1.
- Переключатель DOF (`point`/`planar`/`6dof`) уже объявлен в схеме (`Scenario.dynamics`,
  `State.kind`), но **нигде не используется**: `simulations/flight.py` сегодня всегда строит
  `point_state`, игнорируя `scenario.dynamics`. Добавляем диспетчер и файлы-заглушки
  `rhs_planar.py`/`rhs_6dof.py`, которые типобезопасно падают с понятной ошибкой "ещё не
  реализовано" — без физики M2/M3 (D7 подтверждено пользователем, остаётся в силе).
- Гравитация: протокол `GravityModel.magnitude` расширяется сиблингом `direction` — величина и
  направление как раздельные, компонуемые выборы (plain flat-Earth сейчас, radial/ellipsoidal —
  зарезервированные имена без адаптера). Это и есть ответ на "земная рамка vs рамка стартовой
  площадки" — отдельное поле не нужно, это один и тот же выбор.
  Меняет форму `Environment.gravity` — вынесено как решение с опциями (cost: ломает текущий
  тест "ровно четыре адаптера" и чтение `scenario.environment.gravity.name`).
- Аэродинамика: пользовательское "на самом деле только два типа" подтверждается, но не так, как
  он предполагал — метод Барроумана не становится путём к табличному адаптеру, он остаётся чистой
  функцией геометрия→коэффициенты, питающей линеаризованную модель (так утверждает сам LaTeX-текст,
  §aerodynamics.tex:222-226). Итог: два адаптера (`linearized`, `tabulated`) + один вспомогательный
  модуль (`barrowman.py`), вне реестра. Ничего из этого не подключается к `rhs_point.py` в этой
  стадии — M1 остаётся безлобовым/бездрейфным по построению.
- `Rocket` (бывший `Vehicle`) не хватает `reference_diameter` (d_ref) — добавляем поле, не решение.
- **Все три решения §22 разрешены пользователем:** D1 — переименование Vehicle→Rocket (пользователь
  выбрал вариант, обратный рекомендации); D2 — composite `{magnitude, direction}` на
  `Environment.gravity` (вариант A, совпал с рекомендацией); D3 —
  `models/aerodynamics/barrowman.py`, чистая незарегистрированная L1-функция (совпал с
  рекомендацией). Тикеты разработчику — `dev/docs/task-stage2.md`.

## Table of contents

- [14. Scope and relation to stage 1](#14-scope-and-relation-to-stage-1)
- [15. Rocket vs Vehicle (RESOLVED: renamed to Rocket)](#15-rocket-vs-vehicle-resolved-renamed-to-rocket)
- [16. DOF switch scaffold](#16-dof-switch-scaffold)
- [17. Gravity: magnitude × direction](#17-gravity-magnitude--direction)
- [18. Aerodynamics: linearized + tabulated, Barrowman as a coefficient source](#18-aerodynamics-linearized--tabulated-barrowman-as-a-coefficient-source)
- [19. Reference frame — earth vs launch-site](#19-reference-frame--earth-vs-launch-site)
- [20. Motor at launch, not at rocket definition](#20-motor-at-launch-not-at-rocket-definition)
- [21. Summary of file-level changes](#21-summary-of-file-level-changes)
- [22. Decisions for the user](#22-decisions-for-the-user)
- [23. Rejected options](#23-rejected-options)

## 14. Scope and relation to stage 1

This document is an **addendum**, not a rewrite. It assumes `architecture-stage1.md` (seams §4.2,
config schema §5.1, dynamics rollout §5.4/§5.4.1, registry §6.2, directory structure §7, D7 §9) as
given and cites it by section number rather than restating it. Nothing here revises I1-I6 (§4.3) or
the four seams; everything proposed slots into the existing layering (`config/` L0, `models/` L1,
`dynamics/` L2).

**Confirmed scope constraint (carried over, D7 restands):** M1 (point mass) is the only dynamics
model with real physics this stage. M2 (`planar`) and M3 (`6dof`) get type-checking scaffold only —
state layouts already exist as placeholders (`types/state.py`), RHS placeholders are added below,
but **no equations of motion for M2/M3 are designed or implemented here.**

Also carried over without re-derivation: Seam 3's model-protocol pattern (one `Protocol` per family,
array-in/array-out, ensemble axis), the "no callables in config" rule (§5.1), and the registry
pattern (`family -> name -> ModelInfo`, §6.2, populated only by explicit `register_builtin_adapters`
calls, no filesystem scanning).

## 15. Rocket vs Vehicle (RESOLVED: renamed to Rocket)

**§22 D1 RESOLVED (2026-12-04): the user chose to rename.** `config/vehicle.py`'s `Vehicle` becomes
`config/rocket.py`'s `Rocket`. This overrides this architect's original recommendation ("keep
`Vehicle`") — the comparison table and reasoning that led to that recommendation are kept verbatim
in §22 D1 as a record of what was weighed; everything below and in §21 reflects the *resolved*
name, `Rocket`/`config/rocket.py`, not the original recommendation.

**Still no new/separate wrapper class beyond the rename** — the structural call ("one aggregate
owns mass+aero; motor/gravity/frame/DOF live elsewhere") is unaffected by which name the class
carries. Checking the user's list against what exists, post-rename:

| User's "Rocket" concern | Already in `Rocket`? | Where |
|---|---|---|
| mass: `m`, `I` | Yes | `dry_mass: float`, `inertia_dry: dict[str, float]` |
| aero: `S_ref`, `d_ref`, model-type choice | Partially — `S_ref` (`reference_area`) and the model-type choice (`aero: AeroSelection`) exist; `d_ref` does not | See §18 below (`reference_diameter` is a new field, not a decision) |
| motor NOT part of the rocket | Already true | `Motor` is `config/motor.py`, a `Scenario` sibling field, never nested in `Rocket` (§20) |
| gravity (magnitude/direction) | Not a `Rocket` concern at all | See reasoning below |
| reference frame (earth vs launch-site) | Not a `Rocket` concern at all | See §19 |
| DOF switch (point/2D/3D) | Not a `Rocket` concern — lives on `Scenario.dynamics` | See §16 |

**Why gravity, reference frame and DOF do not belong on `Rocket`, despite the user's framing:** the
user listed these as things "a Rocket" needs, but architecturally they are properties of the
*flight*, not the *hardware*. The same physical vehicle (same mass, same airframe) flies through the
same gravity field and atmosphere regardless of which vehicle it is; conversely the *same*
rocket+motor pair can be simulated at `point`, `planar` or `6dof` fidelity depending on what question
is being asked of a given run — fidelity is a property of the *question*, not of the rocket. That is
exactly why `Environment.gravity` is already an `Environment`-level selection (not a `Rocket` field)
and `Scenario.dynamics` is already a `Scenario`-level literal (not a `Rocket` field, §5.1/§5.4).
Moving them onto `Rocket` would duplicate state that `Scenario` already owns once per launch and
would let a `Rocket` disagree with the `Scenario` it is embedded in about which gravity model or
which fidelity applies — the aggregate (`Scenario`) is the right owner, and it already is the owner.
No change needed; this is the "Rocket is one class whose DOF can be switched" requirement satisfied
at one level up, by construction: the same `Rocket` + `Motor` pair, embedded in `Scenario`s that
differ only in `dynamics`, *is* "switching the Rocket's DOF" from the user's point of view, without
`Rocket` itself needing a DOF field.

**No separate `Rocket` *wrapper* on top of this `Rocket` is introduced** — i.e. the rename satisfies
the naming ask directly; there is still exactly one class (`Rocket`, ex-`Vehicle`) for mass+aero,
and `Scenario` remains the aggregate that pairs it with a `Motor` and a `dynamics` fidelity. Two
classes playing the "Rocket" role (one renamed, one wrapping it) would reintroduce the ambiguity
`types/state.py`'s layout-descriptor pattern (§5.2) was designed to avoid elsewhere.

**Rename blast radius — written down once, so it is not discovered mid-implementation (full
ticket-level breakdown in `task-stage2.md`'s RP-013):**

*Code (`src/`):*
- `config/vehicle.py` -> `config/rocket.py`; class `Vehicle` -> `Rocket`.
- `config/scenario.py`: `from rocket_physics.config.vehicle import Vehicle` -> `...config.rocket
  import Rocket`; field `vehicle: Vehicle` -> `rocket: Rocket`; docstring line 1 ("`vehicle`,
  `motor`, ...") updated.
- `config/selection.py`: `AeroSelection`'s docstring ("Used by `vehicle.py`'s `aero` field") ->
  "`rocket.py`'s `aero` field".
- `config/dispersion.py`: docstring's dotted-path example `{"vehicle.dry_mass": ...}` ->
  `{"rocket.dry_mass": ...}` (the example string only — `Dispersion.fields` keys are free-form, not
  schema-validated against real field paths, so this is a consistency fix, not a behaviour change).
- `simulations/flight.py`: `scenario.vehicle.dry_mass` -> `scenario.rocket.dry_mass`; docstring's
  `Vehicle.dry_mass`/`Vehicle.aero` references -> `Rocket.dry_mass`/`Rocket.aero`.

*Tests:*
- `tests/unit/config/test_vehicle.py` -> `tests/unit/config/test_rocket.py`; import, class name,
  `_make_vehicle()` helper and variable names updated to `Rocket`/`_make_rocket()`/`rocket`.
- `tests/unit/config/test_scenario.py`: docstring wording only ("vehicle, motor, ..." ->
  "rocket, motor, ..."); no functional change — it loads the TOML fixture by file, not by field
  name, so it is correct automatically once the fixture and schema agree.
- `tests/unit/config/test_dispersion.py`: string literal keys `"vehicle.dry_mass"` ->
  `"rocket.dry_mass"` (consistency; both pass either way since `Dispersion` doesn't validate the
  path).
- `tests/unit/types/test_simulation_result.py`: `config_echo={"vehicle": ...}` ->
  `{"rocket": ...}` (same reasoning — `config_echo` is a free-form dict in this test).
- `tests/data/demo_rocket.toml`: `[vehicle]` table -> `[rocket]`, `[vehicle.aero]` ->
  `[rocket.aero]`. **This one is load-bearing, not cosmetic** — `Scenario.validate(...)` reads this
  file as a dict and matches keys against field names, so the TOML table name must track the
  schema's field name exactly.
- `tests/unit/dynamics/test_frames.py`: no change — its uses of the word "vehicle" are generic
  English prose about the physical object, not the class/field name.

*Documentation — flagged, not edited by this pass:*
- `architecture-stage1.md` §5.1's table (`config/vehicle.py` | `Vehicle` | ...) and §7's directory
  tree (`vehicle.py motor.py site.py environment.py`) go stale the moment the rename lands. Per
  the orchestrator's instruction this architect does not edit `architecture-stage1.md` itself —
  flagged here so whoever next touches that file (or `documentation`) knows both lines need a
  "superseded by stage 2's rename, see `architecture-stage2.md` §15" note rather than a silent
  edit of a stage-1 historical record.
- `dev/docs/qa-report-stage1.md` line ~207 (`scenario.vehicle.dry_mass`) is a **historical QA
  report** for work done under the old name — correctly left as-is; it describes what RP-008
  actually did at the time, under the name that was current then. Not part of the rename.
- `dev/docs/task-stage1.md`'s mentions of the word "vehicle" (e.g. line 174, "an invented vehicle")
  are generic English prose, not the class identifier — explicitly **not** part of the rename
  either; noted so no one mistakes a prose hit for a code reference.

`inertia_dry: dict[str, float]` already generalizes across DOF without change: M1 does not read it
at all (no rotational equation, §5.4.1); a future `planar` RHS reads a scalar pitch inertia out of
the same dict by key (e.g. `inertia_dry["pitch"]`); a future `6dof` RHS reads a full tensor the same
way. No change needed now — flagging only so a later agent does not invent a second, typed inertia
field when M2 actually lands.

## 16. DOF switch scaffold

**Already in the schema, already satisfied, no change:** `Scenario.dynamics: Literal["point",
"planar", "6dof"]` (`config/scenario.py`) and `State.kind: Literal["point", "planar", "6dof"]` with
all three layout builders — `point_state(d)`, `planar_state()`, `sixdof_state()` — already present
in `types/state.py`. This is exactly the scaffold the user's DOF-switch request asks for; stage 1
already built it, ahead of being asked, as the §5.4 "forward note".

**Gap found while reading the current code (not a design choice — a bug/omission relative to
stage 1's own intent):** nothing dispatches on `Scenario.dynamics` yet. `simulations/
flight.py::run_flight_from_scenario` **always** calls `point_state(d=d)` and
`make_point_mass_rhs(...)`, regardless of what `scenario.dynamics` says — `scenario.dynamics` is
validated by pydantic but never read. A `Scenario` with `dynamics="planar"` today silently runs
M1 physics. This addendum closes that gap.

**New: a dynamics dispatcher.** Add `dynamics/select.py` (L2, alongside `frames.py`/`forces.py`,
§7's existing `dynamics/` package):

```python
# dynamics/select.py
def resolve_dynamics(
    dynamics: Literal["point", "planar", "6dof"],
    *,
    d: int,  # spatial dimension, point-layout only; ignored for planar/6dof
) -> tuple[State, RHSFactory]:
    """Maps Scenario.dynamics -> (layout, rhs-factory). 'planar'/'6dof' return a factory that
    raises ModelError immediately when called — see rhs_planar.py / rhs_6dof.py — never a
    factory that silently runs point-mass physics under another layout's name."""
```

where `RHSFactory` is "whatever shape `make_point_mass_rhs` already is" (`Callable[..., RHS]`) —
not a new seam, just a name for the existing shape so `rhs_planar.py`/`rhs_6dof.py` can match it.
`simulations/flight.py::run_flight_from_scenario` is changed to call `resolve_dynamics(scenario.
dynamics, d=d)` instead of hardcoding `point_state(d=d)` + `make_point_mass_rhs`.

**New: explicit stub files, not silent fallthrough.** `dynamics/rhs_planar.py` and `dynamics/
rhs_6dof.py` do not exist yet (confirmed by directory listing — only `rhs_point.py`, `forces.py`,
`frames.py` exist); §7's directory tree already reserves their names and one-line purpose. Create
them now as **stub modules**:

```python
# dynamics/rhs_planar.py
def make_planar_rhs(layout: State, **_: Any) -> RHS:
    """M2 (planar/pitch-plane rigid body) is DEFERRED (architecture-stage1.md §9 D7, reaffirmed
    2026-12-04): no equations of motion exist yet. Raises unconditionally rather than running
    wrong physics under a plausible-looking signature."""
    if layout.kind != "planar":
        raise ModelError(f"make_planar_rhs: layout.kind must be 'planar', got {layout.kind!r}")
    raise ModelError(
        "dynamics='planar' (M2) is not implemented yet — deferred per architecture-stage1.md "
        "§9 D7. Ask for M2 explicitly once M1 is built and validated."
    )
```

and symmetrically for `rhs_6dof.py` / `make_6dof_rhs`. Both take the same keyword shape
`make_point_mass_rhs` does (model-output callables) purely so `resolve_dynamics`'s factories are
interchangeable at the call site — the parameters are never used before the `raise`. No new
exception class: `ModelError` (already in `errors.py`) is the right one — "a physics model ...
cannot produce an output for the given state" covers "this model does not exist yet" without
inventing a `NotImplementedModelError` for a single caller.

**Validation still runs.** `Scenario(dynamics="planar", ...)` continues to **validate successfully**
(pydantic has no reason to reject a declared-but-deferred literal) — the failure is deferred to
*build/run* time, inside `resolve_dynamics`'s factory, which is the correct place for it: a
`Scenario` is data, and whether a given dynamics model has code behind it today is a fact about the
package version, not about the data's shape. This matches `rhs_point.py`'s own existing pattern
(`make_point_mass_rhs` raises `ModelError` if `layout.kind != "point"`) — the same discipline
extended to the two deferred branches instead of invented fresh.

**What is explicitly NOT designed here:** M2/M3 state equations, M2/M3 force/moment assembly, the
quaternion module `dynamics/quaternion.py` §7 reserves for M3. Per D7 (reaffirmed), these remain
out of scope until the user asks again.

**Pre-existing, unrelated gap — noted, not fixed here:** `run_flight_from_scenario`'s own docstring
already flags that spatial dimension `d` (1/2/3, point-layout only) "has no `Scenario` field" and
is taken as a caller kwarg (`d=3` default). That gap predates this addendum and is orthogonal to
the `dynamics` (point/planar/6dof) switch this section designs — `d` only matters inside the
`point` branch. Left as a stage-1 residual; folding `d` into the schema is a small, separate
decision the user has not asked for yet (not listed in §22 to avoid scope creep, but flagged here
so it is not silently rediscovered).

## 17. Gravity: magnitude × direction

**Current state:** `models/protocols.py::GravityModel` has exactly one method, `magnitude(altitude)
-> ndarray`, which is all M1's RHS needs — `dV/dt = (T-D)/m - g*sin(theta)` (§5.4.1) uses gravity
only as a scalar magnitude; flat-Earth "down" is already baked into the `sin(theta)`/`cos(theta)`
terms of the flight-path-angle parameterisation, so M1 has never needed a direction *method* at all.
`gravity.tex` (whole file) independently splits the physics the same way the user asked for: magnitude
models (constant — coded; radial/inverse-square and J2 — derived, reserved) and direction models
(flat-Earth — coded target; radial and ellipsoidal/WGS84 — derived, reserved), confirming the split
is physically real, not just a convenient code shape.

**Design: magnitude and direction are two separate protocols/adapters, composed, never one adapter
per combination.**

```python
# models/protocols.py — extend, do not replace
@runtime_checkable
class GravityMagnitudeModel(Protocol):
    """Renamed from today's GravityModel — same single method, same signature."""
    def magnitude(self, altitude: np.ndarray) -> np.ndarray: ...

@runtime_checkable
class GravityDirectionModel(Protocol):
    """New. `position` is deliberately left abstract (ndarray, shape/frame unspecified) — no
    adapter beyond flat-Earth exists yet, and flat-Earth's own implementation ignores the
    argument entirely (direction is position-independent by definition, gravity.tex line 65-69).
    The first adapter that actually needs a *concrete* position representation (radial: distance
    from Earth's centre; ellipsoidal: geodetic lat/lon) is the one that gets to fix this shape —
    deferred by construction, not by oversight, same spirit as protocols.py's own existing
    judgment-call note."""
    def direction(self, position: np.ndarray) -> np.ndarray: ...
```

Composition, not one combinatorial adapter per (magnitude, direction) pair:

```python
# models/gravity/composite.py — new
class CompositeGravity:
    """Wraps one GravityMagnitudeModel + one GravityDirectionModel behind a single object that
    exposes both methods — the shape simulations/flight.py's call site already expects
    (`gravity_adapter.magnitude`), extended with `.direction` for whichever future RHS needs it.
    Adding a reserved magnitude or direction entry later (radial, J2, ellipsoidal) is then one
    new small adapter file, never a new adapter per existing-partner combination."""
    def __init__(self, magnitude: GravityMagnitudeModel, direction: GravityDirectionModel) -> None:
        self._magnitude, self._direction = magnitude, direction
    def magnitude(self, altitude: np.ndarray) -> np.ndarray: return self._magnitude.magnitude(altitude)
    def direction(self, position: np.ndarray) -> np.ndarray: return self._direction.direction(position)
```

**New adapter:** `models/gravity/flat_earth_direction.py::FlatEarthDirection` — `direction(position)`
returns the fixed unit vector `-e_up` (gravity.tex line 65-69), ignoring `position` entirely (it is
genuinely position-independent). Trivial, same shape as today's `ConstantGravity`.

**Registry:** two new families, `"gravity_magnitude"` and `"gravity_direction"` (replacing the
single `"gravity"` family's registration — see schema question below). Registered entries this
stage: `gravity_magnitude.constant` (today's `ConstantGravity`, renamed `ConstantGravityMagnitude`
for symmetry with the new sibling — mechanical rename, same logic), `gravity_direction.flat-earth`
(new). `radial`, `ellipsoidal`, `j2` are **not** registered — selecting them must fail at config
*resolution* time with the registry's existing "no model registered for family.name" `ConfigError`
(`models/registry.py::get`), which already does the right thing with zero new code: an unregistered
reserved name is indistinguishable, by design, from a typo.

**Schema question — this is the real fork, flagged in §22.** `Environment.gravity` is currently a
flat `GravitySelection(family="gravity", name, params)`. Composability needs *two* selections
(magnitude + direction) somewhere on `Environment`, and there are three shapes to choose from
(nested composite field vs. two sibling fields vs. leave schema alone and treat this section as
pure unwired scaffold for now) — see §22, option set "Gravity schema shape". Whichever is chosen,
`simulations/flight.py::run_flight_from_scenario`'s existing `gravity_entry = registry.get
("gravity", scenario.environment.gravity.name)` line (and the registry-population test that locks
`register_builtin_adapters` to "exactly four entries") both need updating — flagged as cost, not a
free rename.

**M1 still only consumes magnitude.** `run_flight_from_scenario` keeps calling
`gravity_adapter.magnitude` exactly as today; `.direction` is unused scaffold this stage, exactly
like the aerodynamics family in §18. Do not wire `.direction` into `rhs_point.py` — there is
nothing in §5.4.1's equations for it to feed.

## 18. Aerodynamics: linearized + tabulated, Barrowman as a coefficient source

**The open question, resolved.** The user's self-correction ("the geometry-derived one ends up
implemented the same as a lookup table — really only two types") and the LaTeX doc's framing
(`aerodynamics.tex` lines 217-226: Barrowman "is a *source* for the linearized coefficients ...
not a source of its own standing as a model") look like they disagree. They do not, once the
*reason* each statement is true is made explicit — this is case **(a)** from the brief, not case
**(b)**: consistent once designed right, no user gate needed on this specific question.

- The user is right that there are **two selectable `AeroModel` adapter *types*.** `AeroSelection.
  name` should offer exactly `"linearized"` and `"tabulated"` — nothing else.
- The LaTeX doc is right that Barrowman is **not** one of those two types. It computes exactly two
  numbers from body/fin geometry — the slope $C_{Z_\alpha}$ and the centre-of-pressure station
  $x_{\text{cp}}$ (`aerodynamics.tex` lines 237-242) — and those two numbers are *consumed by* the
  linearized adapter's own config, the same way a measured/fitted $C_{Z_\alpha}$ would be. Barrowman
  is a **coefficient-generation helper**, not a third model, and critically **not** the same thing
  as a lookup table: a table (`aerodynamics.tex` line 284 on, "coefficients from CFD") is a
  genuinely tabulated, interpolated, *nonlinear* $C(\mathit{Ma}[, \alpha])$ built from real flow
  data (CFD or wind-tunnel); Barrowman is a closed-form, small-angle, subsonic, slender-body
  *approximation* that is linear in incidence by construction (`aerodynamics.tex` lines 270-282
  state its own validity limits: incompressible, subsonic, small incidence — none of which a CFD
  table needs to assume). Collapsing the two into one "tabulated" code path by representing
  Barrowman's output as a degenerate single-point table would make the code simpler at the cost of
  conflating "I measured/computed a real nonlinear surface" with "I used a 1960s slender-body
  closed form valid only near zero incidence and well below Mach 1" — exactly the distinction the
  LaTeX author drew a line under. **Recommendation: do not do that collapse.** The user's instinct
  that "there are only two types" is preserved — faithfully, as two *adapter* types — without
  erasing the physical distinction the LaTeX insists on.

**Concrete design:**

1. `models/aerodynamics/linearized.py` (new, first real implementation):
   ```python
   class LinearizedAeroConfig(pydantic.BaseModel):
       c_x0: float            # axial coefficient, constant to first order (aerodynamics.tex :169)
       c_z_alpha: float       # transverse slope (aerodynamics.tex :165, :175 — single value, the
                               # equal-slope case for n>=3-fold symmetric vehicles)
   class LinearizedAero:
       def coefficients(self, flow: FlowState, controls: ControlState) -> AeroCoefficients: ...
   ```
   `coefficients` implements `C_Z = c_z_alpha * alpha`, `C_X = c_x0` (drag/lift mapped onto the
   existing `AeroCoefficients(drag, lift)` dataclass — §18's "what's NOT changing" below).

2. `models/aerodynamics/tabulated.py` (new, scaffold only — not implemented beyond the shape,
   matching `aerodynamics.tex` line 284 ("neither coded nor derived, blocked on data")):
   ```python
   class TabulatedAeroConfig(pydantic.BaseModel):
       mach: list[float]
       alpha_z: list[float] | None = None     # None => Mach-only table
       cx: list[float]                         # matches the dimensionality mach (x alpha_z) implies
       cz: list[float] | None = None
       # interpolation scheme and out-of-support behaviour: deferred (aerodynamics.tex :297),
       # not fixed by this stage — a later ticket's call once a real data source exists.
   ```
   This stage designs the *shape* only; a real interpolator is not built now — there is no data
   source to validate it against yet (same reasoning `models/README.md` already uses for why aero
   has "none yet").

3. `models/aerodynamics/barrowman.py` (new) — a **pure function, not a registered model, not part
   of `AeroModel`'s protocol or `AeroSelection`'s name enum**:
   ```python
   def barrowman_coefficients(geometry: Mapping[str, float]) -> dict[str, float]:
       """Rocket.geometry (nose/body/fin dict, config/rocket.py) -> {"c_z_alpha": ..., "x_cp":
       ...} by the component build-up (aerodynamics.tex :237-268). Pure, L1 — no I/O, so it is
       NOT a loaders/ module despite the thrust-curve/'.eng' precedent's similar shape (that one
       reads a file; this one only transforms already-validated config values, §5.1's own
       pure-vs-impure line). Caller-invoked explicitly (an fx27 run file, or a future
       loaders-adjacent convenience) to populate LinearizedAeroConfig's params before building a
       Scenario — config/ itself stays pure validation and never calls this (I1/Seam 4)."""
   ```
   Placement — *which* file/layer this helper belongs in — is flagged as a (small, low-stakes)
   decision in §22, since "pure L1 helper outside the registry" is a judgment call, not something
   stage 1's text dictates.

**Reference geometry gap — fixed, not a decision.** `aerodynamics.tex` line 310-313 defines every
coefficient against *two* geometric constants: $S_{\text{ref}}$ (reference area) and $d_{\text{ref}}$
(reference diameter / body caliber) — distinct from `Rocket.length` (overall vehicle length).
`Rocket` (renamed from `Vehicle`, §15/§22 D1) currently has `reference_area` but no `d_ref` field.
Add:
```python
# config/rocket.py
reference_diameter: float = pydantic.Field(gt=0.0)   # d_ref (aerodynamics.tex :307-316)
```
Needed regardless of which aero-model-type decision is made — both `linearized`'s moment/static
margin and `tabulated`'s moment coefficients normalize against $d_{\text{ref}}$, not `length`.

**What's NOT changing:** `AeroCoefficients(drag, lift)` (`models/protocols.py`) keeps its current
two fields. The LaTeX's moment coefficients ($C_{m_\alpha}$, $C_{m_q}$) and $x_{\text{cp}}$ are M2
concerns (the pitch-plane rigid body is the first consumer of a moment, §5.4's M2 row) — adding
moment/center-of-pressure fields to `AeroCoefficients` now would be forward scaffold for a model
that is explicitly deferred (D7), so it is deliberately left for whichever ticket actually builds
M2's force/moment assembly, consistent with `protocols.py`'s own "cheap to revise" judgment-call
license for this family.

**M1 does not consume any of this.** Confirmed from three independent places that agree: this
addendum's own reading of §5.4.1 (zero-lift gravity turn — no lift, no drag coefficient, by
construction), `models/README.md`'s existing note ("M1 is zero-lift by construction... drag hard-
coded to zero in simulations/flight.py"), and `atmosphere.tex` line 29-32 / `aerodynamics.tex` line
182-184 (both say explicitly: nothing a run does today reads an air state or a drag coefficient;
the zero is hard-wired into the RHS, not supplied by a model). **Therefore: `linearized.py`,
`tabulated.py` and `barrowman.py` are forward scaffold only this stage** — built, tested in
isolation (unit tests against the protocol, not against a flight), registered in `models/registry.
py`, but **not** wired into `dynamics/forces.py` or `dynamics/rhs_point.py`. `simulations/
flight.py`'s `drag=lambda t, v: 0.0` line stays exactly as it is. Wiring a real aero adapter into
an RHS is M2's job (where angle of attack first becomes non-zero), not this stage's.

**Registry note (cost, flagged):** adding `aerodynamics.linearized`/`aerodynamics.tabulated`
entries changes `register_builtin_adapters`'s registered set from today's four locked entries to
six — the existing test asserting "exactly four" needs updating. Same shape of change as §17's
gravity split; both are additive registrations, not removals, so lower risk than the gravity
schema question.

## 19. Reference frame — earth vs launch-site

**Not a new concept — this is the same fork §17 already designed, under a different name, and no
separate field is introduced for it.**

"Earth frame" vs "launch-site frame" is, physically, exactly the question `gravity.tex`'s *direction
models* subsection already answers: flat-Earth direction (`ĝ = -ê_up`, the launch-site vertical,
fixed) *is* "launch-site frame" for gravity purposes; radial/ellipsoidal direction (pointing at or
normal to the Earth's centre/ellipsoid) *is* "Earth frame". There is no third, independent "which
frame" knob to add on top of the gravity-direction selection — adding one would create two fields
that have to agree with each other (a `Scenario.frame = "earth"` with `gravity.direction =
"flat-earth"` would be self-contradictory) for no benefit. §17's `GravityDirectionSelection`
*is* this switch.

**What this means for M1 concretely:** `dynamics/frames.py`'s existing rail-to-ENU conversion
(`rail_elevation_to_flight_path_angle`, `rail_azimuth_to_heading`) already assumes a local tangent
plane anchored at `Site` — i.e. it already *is* "launch-site frame," and that is the only frame M1
can meaningfully use: M1's state (`point_state`'s `x, y, h`) carries no absolute Earth-relative
position (no latitude/longitude/ECEF coordinate anywhere in the point layout), so a radial or
ellipsoidal gravity direction has no position to evaluate against inside M1 even once §17's
`GravityDirectionModel.direction(position)` adapter exists for it. §5.4.1 itself confirms this from
the physics side: "M1... has no separate rotating-Earth term." **Already satisfied, no change**
beyond what §17 already designs — flagging this explicitly so no later agent adds a redundant
`Scenario.frame` or `Site.frame` field believing §17's gravity-direction selection does not cover
it.

**When this would stop being true:** the moment a direction model beyond flat-Earth (radial,
ellipsoidal) gets a real adapter, *and* a model needs to evaluate it against something other than
`position ≡ undefined`, is the moment a genuine `position` representation (ECEF, or lat/lon/alt
against `Site`) has to be designed — which is exactly the deferral `GravityDirectionModel`'s own
docstring (§17) already states. That is an M2+/orbital-extension question, not this stage's.

## 20. Motor at launch, not at rocket definition

**Already fully satisfied — no change** (beyond the §15/§22 D1 rename's mechanical field-name
update, `vehicle:` -> `rocket:`). Confirmed directly from `config/motor.py` and `config/
scenario.py`: `Motor` is its own top-level config module, never nested inside `Vehicle`/`Rocket`,
and `Scenario` aggregates what was `vehicle: Vehicle` (now `rocket: Rocket`) and `motor: Motor` as
independent sibling fields (`config/scenario.py` lines 35-36). This already is exactly "a `Rocket`
can exist without a motor; a motor is supplied when a launch/scenario is created, so the same
rocket can fly with different motors across different launches" — a `Rocket` instance has no
reference to any `Motor` and can be validated and constructed on its own; a `Scenario` is what
pairs one `Rocket` with one `Motor` for a given launch, and nothing stops building two `Scenario`s
that share the same `Rocket` with two different `Motor`s. Stage 1 built this correctly ahead of
being asked, under the old name; nothing about the *design* changes here, only the identifier.

## 21. Summary of file-level changes

All three §22 decisions are **RESOLVED** (2026-12-04) — "Depends on §22 decision?" below now names
the *chosen* option rather than an open question; see §22 for the full record.

| File | Change | §22 decision |
|---|---|---|
| `config/vehicle.py` -> `config/rocket.py` | rename file; class `Vehicle` -> `Rocket` | **D1: rename (resolved)** |
| `config/rocket.py` | add `reference_diameter: float` | — (not a decision, independent of D1) |
| `config/rocket.py` | docstring note: "Rocket — the user's own vocabulary; renamed from `Vehicle` 2026-12-04" | **D1** |
| `config/scenario.py` | `vehicle: Vehicle` -> `rocket: Rocket`; import updated; docstring wording | **D1** |
| `config/selection.py` | `AeroSelection` docstring cross-reference `vehicle.py` -> `rocket.py` | **D1** |
| `config/dispersion.py` | docstring example `"vehicle.dry_mass"` -> `"rocket.dry_mass"` | **D1** (cosmetic) |
| `simulations/flight.py` | `scenario.vehicle.dry_mass` -> `scenario.rocket.dry_mass`; docstring refs updated | **D1** |
| `tests/unit/config/test_vehicle.py` -> `test_rocket.py` | rename; `Vehicle` -> `Rocket` throughout | **D1** |
| `tests/unit/config/test_scenario.py` | docstring wording only | **D1** (cosmetic) |
| `tests/unit/config/test_dispersion.py` | string literals `"vehicle.dry_mass"` -> `"rocket.dry_mass"` | **D1** (cosmetic) |
| `tests/unit/types/test_simulation_result.py` | `config_echo` keys `"vehicle"` -> `"rocket"` | **D1** (cosmetic) |
| `tests/data/demo_rocket.toml` | `[vehicle]` -> `[rocket]`, `[vehicle.aero]` -> `[rocket.aero]` | **D1** (load-bearing, §15) |
| `models/protocols.py` | rename `GravityModel` -> `GravityMagnitudeModel`; add `GravityDirectionModel` | — |
| `models/gravity/constant.py` | rename `ConstantGravity`/`Config` -> `ConstantGravityMagnitude`/`Config` | — (mechanical, follows from the protocol rename) |
| `models/gravity/flat_earth_direction.py` | new: `FlatEarthDirection` adapter | — |
| `models/gravity/composite.py` | new: `CompositeGravity` | — |
| `config/environment.py` / `config/selection.py` | `GravitySelection` becomes `{magnitude: ModelSelection, direction: ModelSelection}` | **D2: option A (resolved)** |
| `simulations/flight.py` | `registry.get("gravity", scenario.environment.gravity.name)` -> `registry.get("gravity_magnitude", scenario.environment.gravity.magnitude.name)` | **D2** |
| `models/registry.py` | replace single `gravity.constant` entry with `gravity_magnitude.constant`, `gravity_direction.flat-earth`; update the locked-entry-count test | **D2** |
| `models/aerodynamics/linearized.py` | new, first real `AeroModel` adapter | — |
| `models/aerodynamics/tabulated.py` | new, shape-only scaffold | — |
| `models/aerodynamics/barrowman.py` | new, pure helper, **not registered** | **D3 (resolved): this file, L1, un-registered** |
| `models/registry.py` | register `aerodynamics.linearized`, `aerodynamics.tabulated`; update locked-entry-count test again | — |
| `dynamics/select.py` | new: `resolve_dynamics` dispatcher | — |
| `dynamics/rhs_planar.py` | new: `make_planar_rhs` stub, raises `ModelError` | — |
| `dynamics/rhs_6dof.py` | new: `make_6dof_rhs` stub, raises `ModelError` | — |
| `simulations/flight.py` | `run_flight_from_scenario` calls `resolve_dynamics(scenario.dynamics, ...)` instead of hardcoding `point_state`/`make_point_mass_rhs` | — |
| `dynamics/forces.py`, `dynamics/rhs_point.py` | **no change** — aero/gravity-direction stay unwired this stage | — |
| `architecture-stage1.md` §5.1/§7 | **not edited by this architect** — flagged stale (§15); a staleness note is the follow-up, not a silent rewrite of a stage-1 historical record | **D1** |
| `dev/docs/qa-report-stage1.md` | **not edited** — historical record under the old name, correctly left as-is | **D1** |

Nothing above touches `pyproject.toml` dependencies or lint/line-length config. Ticket-level
grouping and dependency order (which of these land together, and in what sequence) is in
`dev/docs/task-stage2.md`.

## 22. Decisions for the user

### D1 — Rename `Vehicle` to `Rocket`? — **RESOLVED 2026-12-04: rename.**

**Resolution:** the user chose **"Rename to `Rocket`"** — the option this architect did *not*
recommend. Table and original recommendation kept below verbatim as a record of what was weighed;
§15 and §21 above are written against the resolved name. Full blast radius (every file/test/fixture
touched, and the two historical docs deliberately left stale rather than edited) is in §15's
"Rename blast radius" subsection and `task-stage2.md`'s RP-013.

*Purpose:* the user's own vocabulary calls this concept "Rocket"; the codebase calls it `Vehicle`.
Purely a naming question — no behaviour changes either way.

| Option | Pros | Cons | Cost |
|---|---|---|---|
| **Keep `Vehicle`** (recommended) | Zero churn; matches `vehicle.py`, `Scenario.vehicle`, every existing test/doc reference; "Vehicle" is also accurate once motor is excluded (a "rocket" without its motor reads oddly to some, "vehicle" does not) | User's own word for it is "Rocket," so docs/code use a different name than the person who asked for it | None |
| **Rename to `Rocket`** | Matches the user's stated vocabulary exactly; `Scenario.rocket` reads naturally | Touches every import of `Vehicle`, `config/vehicle.py` -> `config/rocket.py`, `AeroSelection`'s docstring cross-references, `architecture-stage1.md`'s own §5.1 table and §7 tree (either edited or left stale with a note), all existing tests referencing `Vehicle` | Small-medium, mechanical, one dedicated ticket |
| **Keep `Vehicle`, add a `Rocket = Vehicle` alias** | Cheapest way to satisfy both vocabularies | Two names for one concept is exactly the ambiguity this package's own conventions (§5.2 layout descriptors) avoid elsewhere; invites a later agent to "pick one" again | Minimal, but discouraged on principle |

*Recommendation:* keep `Vehicle`. The rename is cosmetic, not structural, and this package's own
`architecture-stage1.md` already shows a precedent for correcting user-vocabulary drift via a
docstring note rather than a rename (`Scenario.dynamics`'s naming note, `config/scenario.py` lines
4-7) — same move recommended here. Low stakes either way; included because it was asked directly.

### D2 — Gravity schema shape (`Environment.gravity`) — **RESOLVED 2026-12-04: option A.**

**Resolution:** the user chose **option A — nested composite** `{magnitude: ModelSelection,
direction: ModelSelection}`, matching this architect's recommendation. §17/§21 above are written
against this shape; `register_builtin_adapters`'s locked-count test and
`scenario.environment.gravity.name` -> `.magnitude.name` at the `simulations/flight.py` call site
are the two concrete breaking edits this choice requires (§21).

*Purpose:* where the new magnitude/direction composability (§17) lives in the config schema.

| Option | Pros | Cons | Cost |
|---|---|---|---|
| **A — nested composite** (recommended): `Environment.gravity: GravitySelection` where `GravitySelection` becomes `{magnitude: ModelSelection, direction: ModelSelection}` instead of today's flat `{family, name, params}` | One field, clearly paired; matches the physical pairing gravity.tex itself uses (magnitude models / direction models as two halves of one family) | Breaking schema change: every existing reference to `scenario.environment.gravity.name` (e.g. `simulations/flight.py` line 176) must change to `.magnitude.name`; `register_builtin_adapters`'s locked-count test changes shape, not just count | Medium — one schema file, one call site, one test, all mechanical |
| **B — two sibling fields**: keep `Environment.gravity: GravitySelection` (magnitude only, unchanged), add `Environment.gravity_direction: GravityDirectionSelection` | Zero disruption to the existing `gravity` field/tests/call sites; purely additive | Two fields that are conceptually one choice read as unrelated in the schema; a user filling in a config by hand could set a `gravity_direction` that contradicts an exotic future `gravity` entry with no structural link between them | Low — additive only |
| **C — defer:** add the `GravityDirectionModel` protocol + `FlatEarthDirection` adapter (§17) but do **not** touch `Environment`/`Scenario` at all this stage; leave composability as a standalone, directly-testable mechanism (`CompositeGravity` constructed by hand in a test or by a future `simulations/` call site) until a real consumer of `.direction` exists | Zero schema risk, zero existing-test breakage this stage; matches the "M1 doesn't need this" fact most literally | Doesn't give fx27 (or anyone) a config-level way to *select* a direction model yet — purely a code-level mechanism until someone revisits it | Lowest |

*Recommendation:* **A**, because the user explicitly asked for composability now, and the longer
`Environment.gravity` stays flat, the more call sites accumulate that would need touching when this
is eventually revisited anyway (every new one makes option A's migration cost larger, not smaller).
If minimizing this stage's diff matters more than that, **C** is the defensible fallback — it designs
everything in §17 without touching a single existing test.

### D3 — Where does `barrowman_coefficients` physically live? — **RESOLVED 2026-12-04.**

**Resolution:** the user confirmed **`models/aerodynamics/barrowman.py`**, matching this architect's
recommendation — pure, L1, un-registered, caller-invoked (§18).

*Purpose:* the function is settled (§18) — pure, config-time, geometry-in coefficients-out — but its
file location is a judgment call, not dictated by stage 1's text.

| Option | Pros | Cons |
|---|---|---|
| **`models/aerodynamics/barrowman.py`** (recommended) | Lives next to the `linearized`/`tabulated` adapters it feeds; a reader looking at the aerodynamics family sees all three files together; L1, pure, matches the package's existing layer rule | Not itself an `AeroModel` adapter, so it is visually grouped with things that *are* registered protocol implementations even though it is not one — worth a one-line docstring disclaimer (already included in §18's sketch) |
| **`loaders/geometry.py`** | Groups it with other "turn raw input into config-ready values" helpers (`loaders/motorfile.py`, `loaders/tables.py`) | `loaders/` is specifically the *impure* sidecar layer (§4.2 Seam 4, §7: "the ONLY impure readers") — Barrowman does no I/O at all, so filing it there would be the first pure function in a layer defined by impurity, which is exactly the kind of boundary-blurring §4.2's layering test exists to catch |
| **A `Vehicle` classmethod/validator** (`Vehicle.from_geometry(...)`) | Convenient one-call ergonomics for a caller that only has geometry | Puts physics computation inside `config/`, which §4.3's I1 and §5.1's own rules keep as pure *validation*, not physics — a real layering violation, not just a style choice |

*Recommendation:* `models/aerodynamics/barrowman.py`, L1, un-registered, caller-invoked. This is
the only option that keeps `config/` pure and does not stretch `loaders/`'s own stated purpose.

## 23. Rejected options

- **A `Rocket` class that owns `dynamics`/DOF directly** (one of the user's own phrasings: "the
  Rocket should be ONE class whose dynamics fidelity can be switched"), rejected in favour of
  leaving `dynamics` on `Scenario` (§15/§16): fidelity is a property of a given simulation request,
  not of the hardware, and `Scenario` already owns it. Taken literally, the user's phrasing would
  have `Rocket` and `Scenario` both carry a fidelity field that must then be kept in agreement —
  two sources of truth for one fact. (Independent of the §22 D1 rename: this rejection is about
  where the DOF field lives, not about what the mass+aero class is called.)
- **Collapsing Barrowman into the `tabulated` adapter as a degenerate single-point table** (the
  literal reading of the user's "really only two types" self-correction) — rejected in §18 in favour
  of keeping Barrowman a separate, un-registered helper feeding `linearized`. The LaTeX text's own
  framing (`aerodynamics.tex` lines 222-226) was the deciding evidence, not a judgment call made
  from scratch.
- **A third top-level "reference frame" field** on `Site`/`Scenario`/`Rocket`, rejected in §19: it
  would duplicate the gravity-direction selection (§17) and create a path for the two to disagree
  with each other, for a distinction M1 cannot observe regardless (no absolute-position state
  exists in the `point` layout).
- **Extending `AeroCoefficients` with moment/`x_cp` fields now**, rejected in §18 as premature:
  M2 (the first consumer of a moment) is deferred by D7; adding the fields now is forward scaffold
  for a model that has not been designed yet and whose exact needs are not known.

