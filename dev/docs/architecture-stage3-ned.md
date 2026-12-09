# Stage 3 — adopt NED as the code's ground-frame convention

## Кратко (RU)

- Реальный объём изменений сильно меньше, чем выглядело из описания задачи: NED/ENU явно
  закодирован **только в одном месте** — `models/gravity/flat_earth_direction.py` (вектор
  `(0,0,-1)`, назван "East-North-Up"). Остальные 4 семейства моделей (mass, thrust, atmosphere,
  aerodynamics) уже полностью frame-agnostic — работают со скалярами (высота `h`, время,
  станции в rocket-frame) и ни разу не ссылаются на "up"/ENU.
- `dynamics/rhs_point.py` (M1, единственная реализованная динамика) хранит состояние как
  `(h, V, theta, psi, mass)` — высоту напрямую, не декартов вектор `z`. Это уже
  frame-независимо: `h` означает "высота, положительная вверх" одинаково в ENU и в NED.
  `dynamics/rhs_planar.py`/`rhs_6dof.py` (M2/M3) — незаполненные заглушки, которые всегда
  бросают `ModelError`; там, где реально понадобится декартов вектор позиции и `R(q)`
  (поворот rocket→ground), — это будущий тикет, не этот.
- Внутри самой latex-v2 (`rewrite-pending.md`, запись от 2026-12-08) уже зафиксировано: переход
  ENU→NED в отчёте был **только переименованием подписи фрейма**, ни одна формула с `z`
  численно не менялась — символьное уравнение гравитации `ĝ = ê_gz` всегда означало "вниз".
  Из этого следует главный вывод: смены знака в *физике* нет, но в *декартовом коде* знак
  обязан поменяться, потому что ось `z` раньше смотрела вверх (ENU), а теперь — вниз (NED).
- `R(q)` (поворот rocket-to-ground) помечен в `conventions.tex` как `\restodo` — ещё не
  определён. Проверка показала: ни одна из 5 моделей (gravity/mass/thrust/atmosphere/
  aerodynamics) не нуждается в `R(q)` для своего *собственного* интерфейса — он нужен только
  сборке RHS для M2/M3 (`eq:flight:m3`), которая уже помечена отложенной (architecture-stage1
  §9 D7). Это вынесено в `decision_required #3` — подтвердить, что в объём этого тикета R(q) не
  входит.
- Единственное обязательное изменение кода: знак и имя константы в
  `flat_earth_direction.py` (+ соответствующий тест). Плюс один чисто косметический вопрос —
  переименовать ли заголовок-докстринг `dynamics/frames.py` ("ENU / body / rail frame...") в
  NED, хотя сами функции там уже frame-agnostic (просто градусы→радианы).
- 4 открытых пункта для пользователя — ниже, в `decision_required`.

**Дополнение (расширенный объём, по решению пользователя):** пункт 3 (`R(q)`) и пункт 4
(открытые `\restodo` атмосферы) из первого прохода пользователь решил не откладывать. Ниже
добавлены §5 и §6: конкретное предложение конвенции `R(q)` (представление ориентации, смысл
поворота, формула, куда класть в код — новый `dynamics/attitude.py`, маленькая изолированная
утилита, БЕЗ подключения к заглушкам `rhs_planar.py`/`rhs_6dof.py`) и разбор всех открытых
`\restodo` атмосферы (влажность, число Рейнольдса, выбор источника экспериментальных/
прогнозных данных) с рекомендацией по каждому.

---

## 1. Scope check performed before writing this spec

Read in full: `dev/docs/latex/models/{gravity,mass,thrust,atmosphere,aerodynamics}.tex`,
`dev/docs/latex/appendix/{conventions,model-inventory}.tex`, `dev/docs/latex/systems/flight.tex`,
and the relevant slice of `dev/docs/latex/rewrite-pending.md` (the 2026-12-08 ENU→NED entry).
Read in full: `dynamics/{frames,forces,rhs_point,rhs_planar,rhs_6dof,select}.py`,
`types/{state,trajectory}.py`, `metrics/flight.py`, `models/protocols.py`,
`models/gravity/{flat_earth_direction,composite,constant}.py`, `models/mass/linear_burn.py`,
`models/thrust/constant.py`, `models/atmosphere/constant.py`,
`models/aerodynamics/{barrowman,linearized,tabulated}.py`, `config/site.py`,
`simulations/flight.py`, `models/README.md`, plus `tests/unit/models/
test_gravity_flat_earth_direction.py`. Grepped the whole worktree for `ENU` and for `up`/`e_up`.

Finding that reshapes this ticket's scope: **M2 (`rhs_planar.py`) and M3 (`rhs_6dof.py`) are
pure stubs** — each is a layout-kind guard followed by an unconditional `raise ModelError`, per
architecture-stage1 §9 D7 ("DEFERRED... reaffirmed 2026-12-04... Do not add partial M2/M3
physics here"). The only implemented dynamics model is M1 (`rhs_point.py`), whose state is the
flight-path-angle parameterisation `(h, V, theta[, psi], mass)` — altitude `h` directly, never a
Cartesian `z`. This means the NED/ENU distinction, as a *Cartesian axis-order* question, currently
has **no code to apply to** outside of one dead-code constant. The 6-DOF `pos(3)` field in
`types/state.py::sixdof_state()` exists only as an unimplemented placeholder ("proves the
mechanism generalises... do not extend them").

## 2. The exact NED convention to adopt

Per `flight.tex` nomenclature (`\nomenclature[A]{$x$, $y$, $z$}`) and `conventions.tex`'s `\ai{}`
block:

- **Axes**: `x` = North (downrange when the rail azimuth is the reference heading), `y` = East
  (crossrange), `z` = Down. Right-handed: `ê_gx × ê_gy = ê_gz`.
- **Altitude**: `h = -z` (so `z = -h`). This already matches the code's own `h` field in
  `point_state()`/`Trajectory.altitude` — no change needed there, since the code never stores a
  signed Cartesian `z` for M1 at all, only `h` itself.
- **Gravity direction (flat-Earth)**: `ĝ = ê_gz`, i.e. gravity points along `+z` (down) in this
  frame. Symbolically this equation **did not change** across the ENU→NED relabelling
  (`rewrite-pending.md`, 2026-12-08: "no equation anywhere in the report uses `z` numerically...
  this was a label swap, not an undo of worked physics"; and later, "down-positive, so no sign
  flip is needed" when re-deriving `ĝ = ê_gz` under the NED label). What **does** change is the
  numeric 3-vector a NED-aware implementation returns for `ĝ`: under ENU (z-up) that vector was
  `(0, 0, -1)`; under NED (z-down) the same physical "points down" direction is `(0, 0, +1)`.
  This is the one concrete sign flip this ticket makes in code.
- **Notation**: an unmarked vector (`\bm v`, `\bm r`, `\bm g`) is in this local NED frame; a
  rocket-frame vector carries a superscript `r` (`\bm F^{\,r}_{\text{aero}}`). This superscript
  convention is itself still inside an `\ai{}` block ("Proposals, pending review") in
  `conventions.tex` — not fully ratified — see `decision_required #2`.

### Does the 5-model standalone scope need `R(q)`?

`conventions.tex`'s `\restodo` states plainly: "the transforms between the rocket frame, the
ground (NED) frame and the launch-rail frame; `R(q)`... not yet defined anywhere." Checked each
of the 5 families against this:

| Family | Touches ground frame at all? | Needs `R(q)`? |
|---|---|---|
| Gravity | `direction(position)` — position's frame is deliberately left unspecified by `protocols.py`; flat-Earth ignores it. Magnitude is scalar. | No |
| Mass | Entirely rocket-frame stations/scalars (`m(t)`, `x_m(t)`, `I_yy(t)`, `I(t)`). Never evaluates anything in the ground frame. | No |
| Thrust | Scalar `T(t)` + rocket-frame station `r_t(t)` + rocket-frame direction `ê_T`. `R(q)` rotates `F^r_thrust` into the ground frame only at RHS-assembly time (`eq:flight:m3`), not inside the thrust model itself. | No |
| Atmosphere | Pure function of scalar altitude `h` and time; returns scalar/state fields. No frame vector at all. | No |
| Aerodynamics | `F^r_aero` output is already rocket-frame (settled, unchanged). The *one* equation that touches the ground frame is the angle derivation `v^r_rel = R^T(v - v_wind)` (`aerodynamics.tex` lines ~186-193) — but none of the three existing code adapters (`linearized.py`, `tabulated.py`, `barrowman.py`) perform this step; they all take `FlowState(mach, angle_of_attack)` as an already-resolved scalar input. | No, *for the code that exists today* — see note below |

**Conclusion**: none of the 5 standalone models, as currently coded, need `R(q)` to be defined
to complete this ticket. The `v → (α_y, α_z)` rotation is dynamics-assembly scope that belongs to
M2/M3's RHS, both of which are out-of-scope stubs today. This is flagged explicitly as
`decision_required #3` rather than assumed silently, since the latex itself leaves `R(q)` open.

## 3. File-by-file impact list

**Must change:**

- `src/rocket_physics/models/gravity/flat_earth_direction.py` — flip `_MINUS_E_UP = np.array([0.0,
  0.0, -1.0])` to the NED-down vector `(0.0, 0.0, 1.0)`, rename the constant (it is no longer
  "minus e_up" — e.g. `_E_GZ_DOWN`), and rewrite the module docstring: drop the "plain
  East-North-Up triple" framing, state the NED axis order explicitly, and cite both
  `gravity.tex` lines 65-69 and the `rewrite-pending.md` 2026-12-08 entry as the rationale (no
  symbolic sign flip, only a Cartesian-representation flip).
- `tests/unit/models/test_gravity_flat_earth_direction.py` — `test_flat_earth_direction_points_down`
  currently asserts `direction[-1] < 0.0`; under NED this must become `direction[-1] > 0.0`, and
  its comment ("a unit vector pointing away from 'up'") needs rewording. (Flagged for whoever
  implements this — QA/developer, not edited by this spec.)

**One naming/label question (see `decision_required #1`), no logic change either way:**

- `src/rocket_physics/dynamics/frames.py` — module docstring header reads "ENU / body / rail frame
  definitions and transforms". The two functions it contains
  (`rail_elevation_to_flight_path_angle`, `rail_azimuth_to_heading`) are plain degree→radian
  conversions with no ENU-specific math baked in — confirmed by reading both bodies. Relabelling
  the header to NED is a zero-risk, zero-behaviour-change edit.

**Confirmed unaffected (read in full, no ENU/NED/"up" reference found):**

- `src/rocket_physics/models/mass/linear_burn.py` — rocket-frame/scalar only.
- `src/rocket_physics/models/thrust/constant.py` — scalar `T(t)`, no frame vector.
- `src/rocket_physics/models/atmosphere/constant.py` — scalar `ρ(altitude)`.
- `src/rocket_physics/models/aerodynamics/{linearized,tabulated,barrowman}.py` — scalar
  coefficients + rocket-frame stations only.
- `src/rocket_physics/dynamics/forces.py` — scalar `T - D` along the velocity vector.
- `src/rocket_physics/dynamics/rhs_point.py` — uses `h` (altitude) and `theta`/`psi` (angles from
  local horizontal / compass heading), none of which are Cartesian-axis-sensitive.
- `src/rocket_physics/dynamics/{rhs_planar,rhs_6dof,select}.py` — unimplemented stubs, out of
  scope (architecture-stage1 §9 D7).
- `src/rocket_physics/types/{state,trajectory}.py` — `point_state()` stores `h` directly;
  `planar_state()`/`sixdof_state()`'s `pos` field is an unbuilt placeholder.
- `src/rocket_physics/metrics/flight.py` — reads `trajectory.altitude` (= `h`).
- `src/rocket_physics/models/protocols.py` — `GravityDirectionModel.direction(position)`'s frame
  is deliberately left unspecified by its own docstring; still true, no change.
- `src/rocket_physics/config/site.py` — `rail_azimuth`/`rail_elevation` are compass-bearing/
  elevation floats, frame-independent.
- `src/rocket_physics/simulations/flight.py` — resolves `gravity_adapter.direction` (so config
  validates it) but only ever passes `.magnitude` into the M1 RHS; `.direction` stays unconsumed
  dead code either way, same as today.

**Historical record, not live code — flagged, not touched by this ticket:**

- `dev/docs/architecture-stage1.md` (directory-tree comment, line ~585) and
  `dev/docs/architecture-stage2.md` (line ~448, "rail-to-ENU conversion") both still say "ENU".
  These are frozen stage-record documents describing past decisions, not a living spec — see
  `decision_required #1` for whether to touch them at all.

## 4. Per-model task breakdown (public interface per latex-v2)

### Gravity
- Interface unchanged: `magnitude(altitude) -> scalar`, `direction(position) -> unit vector`. No
  renames — the existing protocol method names already match `g(h)`/`\hat{\bm g}(\bm r)`.
- Only change: the numeric constant and its name/docstring in `flat_earth_direction.py` (above).
- Nothing else in `gravity.tex` is coded (radial, J2, ellipsoidal, numerical field are all
  `\notsim{not coded}`) — no further action.

### Mass
- Interface per `mass.tex`: `m(t)`, `r_m(t)`/`x_m(t)` (rocket-frame station only), `I_yy(t)`,
  `I(t)` (rocket-frame tensor). Entirely rocket-frame — **no code change for the NED switch.**
  `LinearBurnMass.flow_rate(t)` already matches `\dot m(t)` from `eq:mass:prop`; no symbol
  renames needed.
- The CoM-vector and inertia-tensor equations (`eq:mass:inertia-tensor`, `r_m(t)` itself) are
  `\notsim{not coded}` — nothing to touch regardless.

### Thrust
- Interface per `thrust.tex`: `F_thrust = T ê_T` (scalar `T`, rocket-frame direction), `r_t(t)`
  (rocket-frame station). `ConstantThrust.thrust(t, ambient_pressure) -> T` already matches.
  **No code change for the NED switch** — thrust never evaluates a ground-frame quantity in its
  own equations; `R(q)` only enters when `F^r_thrust` is rotated into the translational equation
  at RHS-assembly time (`eq:flight:m3`), which is out of this ticket's scope.
- `model:thrust:direction`/`:noise`/`:grain` are all `\notsim{not coded}` — no action.

### Atmosphere
- Interface per `atmosphere.tex`: data-source models take `h` and return `(ρ, p_a, T_a[, a, μ])`.
  `ConstantAtmosphere.state(altitude) -> AtmosphereState(density=...)` already matches this shape
  exactly, and since `altitude` means the same physical thing under NED (`h = -z`, unchanged),
  **no code change for the NED switch.** Recommend pinning down explicitly, as a documented
  convention rather than a code change: every caller of `.state()` passes `h` (altitude,
  positive-up), never a raw signed `z` — this is already true today by construction (no caller
  has a `z` to pass) but worth stating once this ticket's convention doc lands, so a future M2/M3
  caller doesn't pass `z` by mistake.
- **Sign-off on extending `AtmosphereState`** (for the ISA + `WyomingSoundingAtmosphere` tasks
  below): add `pressure_a: np.ndarray | None = None` and `temperature_a` — but spelled
  `ambient_pressure`/`ambient_temperature`, matching the name `ThrustModel.thrust()` already
  uses for the identical $p_a$ quantity in this same `protocols.py` file, rather than a second,
  competing spelling for one quantity; optional/default-`None` so `ConstantAtmosphere` stays
  untouched, consistent with the protocol's own stated "cheap to revise" judgment-call license.
- **New task (expanded scope, user decision — see §7):** a `WyomingSoundingAtmosphere` adapter
  (file-based, no network fetch), loading the experimental-tier CSV shape documented in §7,
  exposing `.state(altitude)` against the existing `AtmosphereState` shape, interpolating `(ρ,
  p_a, T_a)` over the file's own geopotential height column, converting its `mixing ratio_g/kg`
  column to the canonical `w` (kg/kg) per §6.1's decision, and falling back to the ISA tier
  above the sounding's own top (per §6.3/6.4's recommendation — note ISA itself is still
  `\notsim{not coded}`, so this adapter's fallback path needs ISA built alongside it, or a
  narrower fallback — e.g. holding the last in-file sample — if ISA is not in this same ticket's
  budget; flagged as an open sizing question for whoever picks this task up, not re-litigated
  here). The projected (GFS/HRRR) tier stays untouched/`\restodo`.

### Aerodynamics
- Interface per `aerodynamics.tex`: `F^r_aero = (A_x, A_y, A_z)` and `r_cp` are already
  rocket-frame and already carry the `r` superscript in the latex — settled, unchanged. The one
  ground-frame-touching equation (`v^r_rel = R^T(v - v_wind)` → `α_y, α_z`) is not implemented by
  any of the three existing adapters, which all consume `FlowState(mach, angle_of_attack)` as an
  already-resolved scalar. **No code change for the NED switch** in
  `{linearized,tabulated,barrowman}.py`.
- Forward-compatibility note (not actionable now): whichever future ticket builds M2/M3's RHS
  assembly is the one that will actually construct `v^r_rel` from ground-frame `v`/`v_wind` under
  this ticket's NED convention, and will need `R(q)` defined to do it.

## decision_required

1. **Relabel `dynamics/frames.py`'s "ENU" docstring header now, or leave it until M2/M3 land?**
   Options: (a) fix the live-code docstring now (one line, zero behaviour change, removes a
   misleading label from code a reader might otherwise trust); (b) leave it — the functions are
   frame-agnostic unit conversions today, so the stale label is currently inert; (c) also rewrite
   the frozen `architecture-stage1.md`/`architecture-stage2.md` historical mentions for
   consistency.
   **Recommendation:** (a) — cheap and removes a live-code trap; leave the frozen stage-record
   docs (b)/(c) untouched, consistent with treating them as history rather than a living spec.

2. **The rocket-frame superscript convention (`\bm F^{\,r}_{\dots}`) is itself still inside an
   `\ai{}` "pending review" block in `conventions.tex`.** `thrust.tex`/`mass.tex`'s rocket-frame
   vectors do not yet carry the `r` superscript the way `aerodynamics.tex`'s `F^r_aero` does. Does
   this architecture ticket need to wait on that latex ratification, or is it safe to proceed
   since none of the 5 models' *code* interfaces echo LaTeX superscripts anyway (they return plain
   scalars/arrays)?
   **Recommendation:** proceed — this is latex-only housekeeping that doesn't change any code
   signature in this ticket; flag it to whoever next edits `conventions.tex`.

3. **Confirm `R(q)` is genuinely out of this ticket's scope.** ~~This spec concludes none of the
   5 standalone models need `R(q)` for their own interface — it only matters once M2/M3's RHS
   assembly is built (already deferred per architecture-stage1 §9 D7). Is that scoping correct, or
   should this ticket also stub out a placeholder `R(q)`/attitude-rotation convention now so M2/M3
   doesn't have to invent one later?~~
   **SUPERSEDED (user decision):** the user rejected deferring this. `R(q)` — the convention,
   formula and a small standalone utility (not wired into the M2/M3 RHS stubs) — is now in scope.
   See **§5** below for the full proposal and **decision_required #5**.

4. **Atmosphere's own open items** (humidity-form choice, Reynolds-number consumer question,
   experimental/projected data-source picks — all `\restodo` in `atmosphere.tex`) are unrelated to
   the NED switch. ~~Should this ticket touch any of them, or leave them exactly as the latex's own
   backlog already tracks?~~
   **SUPERSEDED (user decision):** the user asked for these to be resolved now too, even though
   they are independent of the NED switch itself. See **§6** below and
   **decision_required #6-#7**.

---

## 5. `R(q)`: the rocket-to-ground(NED) rotation convention

Scope, as directed: define the convention and formula, and add **one small, isolated,
pure utility** that constructs/applies it — not wiring it into `rhs_planar.py`/`rhs_6dof.py`,
both of which stay the unconditional-raise stubs they are today (architecture-stage1 §9 D7 still
holds for the *dynamics assembly*; only the attitude-rotation *primitive* itself moves out of
`\restodo`). Nothing in this section asks `make_planar_rhs`/`make_6dof_rhs` to stop raising.

### 5.1 What `eq:flight:m3` already settles, vs. what is still open

`flight.tex`'s own usage of `R(q)` fixes two things that are *not* re-opened here:

- **Direction.** `m dv/dt = F_weight + R(q)(F^r_thrust + F^r_aero)` — `R(q)` is explicitly named
  "the rocket-to-ground rotation" in the line right after the equation. So `R(q)` takes a
  rocket-frame vector's components and returns that *same physical vector's* components in the
  ground (NED) frame: `v_ground = R(q) v^r`. This spec does not relitigate that direction.
- **State representation.** `flight.tex` already commits to a quaternion over Euler angles for
  M3's attitude state, specifically to avoid the gimbal-lock singularity "a near-vertical ascent
  sits close to" — and gives its kinematics, `dq/dt = (1/2) q ⊗ (0, ω)`. So "quaternion vs Euler"
  is **not** a fresh choice this ticket is reopening either; it is already made, in the latex,
  for a documented physical reason specific to this vehicle class.

What is genuinely open, and what this section resolves: the exact **formula** that turns the
quaternion `q` into the 3×3 matrix `R(q)`, the **component-order/multiplication convention** for
`q` itself (several incompatible ones coexist in the aerospace literature), and **where** that
formula lives in code.

### 5.2 Rotation "sense" — resolved by using DCM terminology, not "active/passive"

"Active vs. passive" is a well-known false fork here: both labels are used inconsistently across
textbooks for exactly the operation §5.1 already fixed. This spec sidesteps the ambiguity rather
than resolving it: `R(q)` is specified purely by what it does to components —
*same physical vector, two different bases* — `v_ground = R(q) v^{r}` — using the "body-to-NED
direction cosine matrix" terminology Stevens & Lewis and Etkin (both already `conventions.tex`'s
own cited references for the rocket frame) use for exactly this operation. No "active/passive"
label is attached to it anywhere in the code or the eventual latex entry, precisely to avoid the
ambiguity this term carries.

### 5.3 Quaternion convention

Hamilton product, **scalar-first** component order `q = (q0, q1, q2, q3)`, `q0` the scalar part —
matching `flight.tex`'s own kinematics equation (`q ⊗ (0, ω)` is a Hamilton product) and
`conventions.tex`'s notation rules (bold `\bm q` is a 4-vector by rule 3, no component order
stated yet — this spec proposes scalar-first as the missing piece). Unit-norm by construction,
but `flight.tex` itself warns the constraint is "not [preserved] numerically" by the integrator —
so the `R(q)` utility defensively renormalizes `q` internally (divide by its own norm) before
building the matrix, rather than trusting the caller or silently returning a non-orthogonal
matrix from a drifted `q`.

### 5.4 The formula

For unit `q = (q0, q1, q2, q3)`:

```
R(q) = [[q0²+q1²-q2²-q3²,   2(q1q2-q0q3),       2(q1q3+q0q2)    ],
        [2(q1q2+q0q3),       q0²-q1²+q2²-q3²,   2(q2q3-q0q1)    ],
        [2(q1q3-q0q2),       2(q2q3+q0q1),       q0²-q1²-q2²+q3²]]
```

so that `v_ground = R(q) @ v_rocket`. This is the standard Hamilton-quaternion-to-DCM formula
under the scalar-first convention; it reduces to the identity at `q = (1,0,0,0)` and is
orthogonal (`R(q)^T = R(q)^{-1}`, `det(R(q)) = +1`) for any unit `q` — the two properties the
utility's own unit tests must check directly, independent of any flight scenario.

### 5.5 Where it lives: new `dynamics/attitude.py`, not `frames.py`

Recommend a **new** module, `dynamics/attitude.py`, rather than extending `frames.py`. Reasons:

- `frames.py`'s own docstring already scopes itself narrowly and deliberately: "Body-frame axes
  and a full rail-to-[ground] rotation matrix are M2+ scope... not built here." That line reads
  as *this file is for the rail/launch-site anchoring fact, not attitude kinematics* — folding
  `R(q)` into it would blur a boundary the file itself already drew.
  `frames.py`'s docstring header ("ENU/body/rail frame definitions and transforms") is being
  relabeled to NED anyway (decision #1); a fresh, correctly-labeled file for the genuinely new
  content avoids re-litigating that file's scope at the same time.
  A separate module also means `dynamics/attitude.py`'s own future unit tests exercise exactly
  one concern (quaternion → DCM), with no risk of a later M2/M3 ticket conflating "unit
  conversion for the rail" with "attitude rotation" inside one file's test suite.

**Proposed public surface — updated per the final decision below (Option B, `scipy`-backed):**
the public signature stays scalar-first `(q0, q1, q2, q3)` — the project's own convention
everywhere else (`flight.tex`'s kinematics, §5.3 above) — and the scalar-first ↔ `scipy`
scalar-last `[x, y, z, w]` reindex happens internally, once, in exactly one place, documented
explicitly in the docstring so a reader never has to guess at it from the call site:

```python
def rotation_matrix(q: np.ndarray) -> np.ndarray:
    """q: (..., 4) scalar-first unit quaternion (q0, q1, q2, q3), q0 the scalar part — the
    project convention (flight.tex kinematics, conventions.tex notation), NOT scipy's own
    [x, y, z, w] scalar-last order. Returns R(q): (..., 3, 3), the rocket-to-ground(NED)
    direction cosine matrix (eq:flight:m3), s.t. v_ground = R(q) @ v_rocket.

    Internally: renormalizes q (flight.tex warns the unit-norm constraint is not preserved
    numerically by the integrator), reindexes scalar-first -> scalar-last once
    ([q1, q2, q3, q0]) and delegates to
    scipy.spatial.transform.Rotation.from_quat(...).as_matrix(). This is the ONLY place in the
    module the reindex happens -- no other function re-derives it.
    """

def rotate_rocket_to_ned(q: np.ndarray, v_rocket: np.ndarray) -> np.ndarray:
    """Convenience wrapper: rotation_matrix(q) @ v_rocket, v_rocket: (..., 3) -> (..., 3)."""
```

Both carry the leading-ensemble-axis shape convention (`...`) every other model/dynamics
function in this codebase already uses (`protocols.py`'s own stated rule, §4.2 D3) — so this
utility is unit-testable today exactly as asked, over plain `(4,)`/`(3,)` or ensemble-batched
inputs, with no dependency on `rhs_planar.py`/`rhs_6dof.py` existing at all.

**Test requirement, specific to the reindex risk (per the final decision):** the unit tests must
not validate the reindex circularly (i.e. must not just assert `rotation_matrix(q)` matches
whatever `scipy` itself returns for the reindexed input — that would only prove the reindex is
*consistent*, not that it is *correct*). Instead, construct a handful of quaternions by hand
(identity `(1,0,0,0)`; 90°/180° about each of the three axes; at least one generic non-axis-
aligned case) and assert `rotation_matrix(q)` against the **§5.4 formula's own known numeric
values** for those same quaternions, computed independently of `scipy`. Keep the orthogonality
(`R^T = R^{-1}`) and `det(R) = +1` property tests from §5.4 as well — they catch a different bug
class (a broken renormalization or a non-unit `q` slipping through) that the hand-checked values
alone would not.

### decision_required #5 — attitude representation / `R(q)` construction

| Option | What it is | Pros | Cons | Cost impact |
|---|---|---|---|---|
| A. Hand-rolled Hamilton DCM, scalar-first | New `dynamics/attitude.py`, the §5.4 formula written directly against `q=(q0,q1,q2,q3)`, no new dependency. | Code reads 1:1 against the eventual `conventions.tex` entry — no index reshuffling between "what the symbol is" and "what the array index is"; keeps one quaternion convention project-wide (same Hamilton product `flight.tex` already uses for `dq/dt`); dependency-minimal, consistent with this codebase's existing L1 "pure, no I/O" style. | ~10-15 lines of formula plus defensive renormalization need their own focused unit tests (orthogonality, `det=+1`, a few known rotations) — a small but real new surface `scipy` would supply pre-tested. | Small, bounded: one new file + one new test file. |
| **B. Wrap `scipy.spatial.transform.Rotation`** (**chosen**) | `scipy` is already a project dependency; build `R(q)` via `Rotation.from_quat(...).as_matrix()`. | Zero new rotation math to verify — scipy's own extensive test suite backs it; less code to maintain long-term. | `scipy`'s `Rotation` uses **scalar-last** `[x,y,z,w]` ordering internally, opposite to the scalar-first `q=(q0,q1,q2,q3)` this report's notation implies — every call site needs a silent reindex, which is exactly the kind of off-by-one-component bug class that is easy to get wrong once and hard to notice in a unit test that only checks the identity rotation. Breaks the project's own docs↔code 1:1 naming convention (`models/README.md`) at the one place component order actually matters. | Lowest raw line count, but the reindex adapter needs its own explicit test (not free, just smaller). |
| C. Defer the quaternion formula; only generic Euler/raw-3×3 helpers now | No `R(q)` from a quaternion at all yet — wait until an actual M2/M3 quaternion state exists to validate against. | Zero speculative code; avoids locking a convention in before a real consumer exists. | Directly contradicts the explicit instruction to stop deferring `R(q)`; leaves `conventions.tex`'s `\restodo` exactly as open as today. Listed only as the "what we are explicitly rejecting" contrast. | Lowest, but does not satisfy the requirement. |

This spec originally recommended **A**. **Final decision (user): B** — wrap
`scipy.spatial.transform.Rotation`, with the public signature kept scalar-first and the
scalar-first↔scalar-last reindex confined to one documented internal spot, plus the
non-circular hand-checked test requirement above to cover the risk flagged under B's "Cons".
See the closing **Final decisions** section at the end of this document.

---

## 6. Atmosphere's open `\restodo` items — now in scope

Re-read `dev/docs/latex/models/atmosphere.tex` directly for this section (not from memory). Four
open items, each addressed below with a resolution, a recommendation, and whether it is a
genuine judgment call (`decision_required`) or a non-decision today.

### 6.1 Humidity form and input type (`atmosphere.tex` lines ~154-156) — decision_required #6

> "Decide which of the two forms above the simulator carries, and what humidity input it
> expects: mixing ratio, specific humidity and relative humidity are three different inputs, and
> the data sources do not agree on which they publish."

**Current code reality:** no code consumer exists yet either way — `ConstantAtmosphere`, the
only coded tier, states density outright and takes no humidity input at all; ISA/experimental/
projected (the tiers that would actually use a humidity correction) are all `\notsim{not coded}`.
So nothing in this ticket's file-impact list changes regardless of the answer. This is, however,
a genuine judgment call with downstream consequences once those tiers are built — worth pinning
now so a later ticket doesn't have to re-derive it, which is why it is still flagged
`decision_required` rather than filed as a pure non-decision like §6.2.

**Recommendation:**
- **Form:** the virtual-temperature form, `T_v = T_a(1+0.608w)`, `ρ = p_a/(R T_v)` — already
  fully derived in `atmosphere.tex` with its constants pinned (Wallace & Hobbs eq. 3.60,
  `R_d`/`R_v` already tabulated in `appendix/constants.tex`). It is algebraically simpler than
  the Dalton's-law partial-pressure form and the two are the same relation per the latex's own
  text ("the vapour term absorbed into an effective temperature") — no information is lost by
  preferring it.
- **Canonical internal input: mixing ratio `w`.** It is the symbol the already-derived equation
  uses directly, and the one real data-source tiers disagree on supplying (soundings/forecasts
  variously publish RH%, specific humidity, or dewpoint). Recommend: each data-source adapter
  converts whatever it natively publishes into `w` at ingestion time, so every downstream
  consumer of the atmosphere model only ever sees `w` — a boundary-conversion pattern, not a
  model-interface change.

**Final decision (user): confirmed as recommended** — virtual-temperature form, mixing ratio
`w` as the canonical internal input.

### 6.2 Reynolds-number consumer (`atmosphere.tex` lines ~205-206) — non-decision, no action

> "Settle whether any planned coefficient model is Reynolds-dependent. If none is, this
> subsubsection stays a documented non-choice."

Checked directly: `models/aerodynamics/{linearized,tabulated,barrowman}.py` — the only
`AeroModel` family members that exist or are even sketched — take `(mach, angle_of_attack)` or
geometry alone; `FlowState` (`protocols.py`) has no Reynolds field, and nothing in
`model-inventory.tex`'s family list proposes one. There is no current, and no currently-planned,
consumer. **This is a plain non-decision**: leave viscosity exactly as the latex already states
it — "a reserved name and formula with no consumer anywhere else in this document" — and revisit
only if a future skin-friction/boundary-layer-dependent aero model is actually proposed. No
action for this ticket.

### 6.3 / 6.4 Experimental and projected atmosphere data sources (`atmosphere.tex` lines ~83-84,
~97) — decision_required #7

> Experimental: "Pick a station/archive for this report's launch site, and the fallback the
> model carries above the sounding's own top."
> Projected: "Pick the specific product and lead time for an actual launch."

**Both are blocked on the same missing input, not on analysis:** a concrete real launch site
(latitude/longitude) and, for the projected tier, an actual launch date. Checked
`config/site.py`, `tests/data/demo_rocket.toml` and `tests/unit/config/test_site.py` — every
latitude/longitude value found is a schema-validation placeholder, not a real site. Nothing in
`dev/docs/` names an actual intended launch location or date either. These two picks are
**data-dependent judgment calls that cannot be resolved by an architecture pass alone** — they
need the user (or whichever later ticket has a real launch planned) to supply a site/date.

**Recommendation, conditional on a real site/date becoming available:**
- **Experimental tier:** University of Wyoming sounding archive or NOAA IGRA v2.2 — the latex
  already names both as "the two standard public sources," so either is a reasonable default
  once a station near the real site is identified. **Fallback above the sounding's own top:**
  the ISA tier — it is the next tier up in this model's own hierarchy, needs no extra data, and a
  rubber sounding balloon's typical burst altitude (29-35 km, per the latex's own citations) is
  already well above this report's stated flight regime, so the fallback band is rarely
  exercised in practice.
- **Projected tier:** GFS for longer lead times or a non-CONUS site (global coverage,
  13 km/6-hourly); HRRR for a CONUS site needing a short-lead, higher-resolution forecast close
  to a real launch window (3 km/hourly, out to 18-48 h) — exactly the distinction the latex
  itself already draws between the two.

**If no real launch site/date exists yet for this project** (the current state, as far as this
spec could determine): recommend explicitly recording that both picks stay deferred/blocked-on-
input rather than silently choosing a placeholder station or product now — a placeholder picked
without a real site would read as a resolved decision later, which is worse than an honest
`\restodo`.

**Final decision (user):** the blocker above is resolved for the **experimental** tier — the
user supplied a real Wyoming-sounding sample file and wants that tier **built now**, as a
**file-based parser only** (no network auto-fetch — explicitly rejected). The **projected**
tier (GFS/HRRR) stays exactly as recommended above: deferred/`\restodo`, since no launch
date/forecast product was supplied. See **§7 (new)** below for the file's actual shape and the
resulting adapter task, and the closing **Final decisions** section for the summary.

---

## 7. Experimental atmosphere tier: the supplied Wyoming sounding file

Read directly: `temporary/2026120900-06610.csv` (2,893 data rows + 1 header row). Its actual
shape does **not** match the classic fixed-width ~50-level University of Wyoming sounding page
some code might assume from the name:

```
time, longitude, latitude, pressure_hPa, geopotential height_m, temperature_C,
dew point temperature_C, ice point temperature_C, relative humidity_%, humidity wrt ice_%,
mixing ratio_g/kg, wind direction_degree, wind speed_m/s
```

- **Per-second high-rate balloon telemetry, not a coarse level table** — 2,893 rows at
  roughly 1 Hz (`time` column: `2026-12-08 23:00:08` through `23:48:10`, ~48 minutes), each row a
  full lat/lon/pressure/temperature/humidity/wind fix. `longitude`/`latitude` drift row to row
  (the balloon's own horizontal track) — not needed by the atmosphere model itself (which only
  ever indexes by altitude/`h`), but present in every row regardless.
- **Altitude column is `geopotential height_m`**, not pressure-altitude or a separate `h` —
  ranges from 491 m to 16,074 m across the file (sample's first and last rows). This is the
  column to interpolate over for `.state(altitude)`.
- **Mixing ratio is already supplied directly** — `mixing ratio_g/kg`, e.g. `3.72` near the
  surface down to `0.00` at the file's top. Per §6.1's decision, convert g/kg → kg/kg
  (÷1000) to get the canonical `w`; **no RH/dewpoint back-conversion is needed for this file**,
  since it already carries `w` natively. (A real adapter built against the *classic* fixed-width
  Wyoming page format, if one is ever supplied later, would need the RH→w or dewpoint→w
  conversion `atmosphere.tex`'s Dalton's-law form gives — noted here as a forward-compatibility
  remark only, not a requirement of this ticket.)
- Other columns available but not needed by `AtmosphereState` today: `dew point temperature_C`,
  `ice point temperature_C`, `relative humidity_%`, `humidity wrt ice_%`, `wind direction_degree`,
  `wind speed_m/s` (the last two are wind-model inputs, not atmosphere — out of this ticket's
  family). `pressure_hPa` and `temperature_C` map directly to `p_a` (×100 for Pa) and `T_a`
  (+273.15 for K).
- No missing-value sentinel (e.g. `/////`, `-9999`) was observed anywhere in the sample file —
  not a guarantee for every real Wyoming export, but not a problem this specific file presents.

### Resulting task: `WyomingSoundingAtmosphere`

- Loads this CSV shape from a file path (no network I/O — explicitly rejected by the user).
- Reads `geopotential height_m`, `pressure_hPa`, `temperature_C`, `mixing ratio_g/kg` per row;
  ignores `time`/`longitude`/`latitude`/the two dew/ice-point columns/wind columns for this
  family's own purposes.
- Converts: `p_a = pressure_hPa * 100` (Pa), `T_a = temperature_C + 273.15` (K),
  `w = mixing_ratio_g_kg / 1000` (kg/kg, canonical per §6.1).
- `.state(altitude)` interpolates `(ρ, p_a, T_a)` — density itself via the virtual-temperature
  form `T_v = T_a(1 + 0.608 w)`, `ρ = p_a/(R T_v)` (§6.1) — over the file's own geopotential
  height column, matching the existing `AtmosphereState` protocol shape
  (`models/protocols.py`) so it is a drop-in alongside `ConstantAtmosphere`.
- **Fallback above the sounding's own top:** the ISA tier, per §6.3/6.4's recommendation — but
  ISA itself is still `\notsim{not coded}` anywhere in this codebase today. Sizing note for
  whoever picks up this task: either build a minimal troposphere-only ISA alongside this
  adapter (small, `atmosphere.tex`'s own closed form, lines ~52-65), or narrow this adapter's
  fallback to something cheaper for a first cut (e.g. holding the last in-file sample constant
  above the sounding's top, clearly logged as an approximation) and upgrade to ISA once that
  tier exists. Not resolved here — left as an explicit sizing call for the implementation ticket,
  not silently assumed.
- Forward-compat remark (not required now): a real adapter will likely want to also accept the
  classic fixed-width sounding-page format if/when that shape shows up from a different station
  or archive, with its own RH/dewpoint→`w` conversion path. Out of scope for this ticket, which
  is scoped to the one supplied file's shape.

---

## Decisions (final — closes out §§5-7)

All three items the user reviewed from the first `decision_required` pass are now settled. This
section is a closing summary; §5-§7 above carry the full reasoning and are left as written.

1. **`R(q)` construction (decision_required #5): Option B.** Wrap
   `scipy.spatial.transform.Rotation` rather than the hand-rolled formula this spec originally
   recommended (Option A). `dynamics/attitude.py` (new file, per §5.5) exposes
   `rotation_matrix(q)` / `rotate_rocket_to_ned(q, v_rocket)` with a **scalar-first** public
   signature `(q0, q1, q2, q3)` — the project's own convention everywhere else — doing the
   scalar-first↔scipy's scalar-last `[x,y,z,w]` reindex **internally, once, in one documented
   place**. Unit tests must hand-check `rotation_matrix(q)` against the §5.4 formula's own known
   values for a handful of quaternions (identity, 90°/180° about each axis, one generic case) —
   not circularly against `scipy`'s own output — plus the orthogonality/`det=+1` property tests.
   Not wired into `rhs_planar.py`/`rhs_6dof.py` (both stay unconditional-raise stubs).

2. **Atmosphere humidity (decision_required #6): confirmed as recommended.** Virtual-temperature
   form (`T_v = T_a(1+0.608w)`, `ρ = p_a/(R T_v)`), mixing ratio `w` (kg/kg) as the canonical
   internal input across every atmosphere adapter.

3. **Atmosphere data sources (decision_required #7): split outcome.**
   - **Experimental tier — in scope now, file-based only, no network fetch.** New
     `WyomingSoundingAtmosphere` adapter (§7) built against the real sample file the user
     supplied (`temporary/2026120900-06610.csv`) — per-second telemetry CSV, altitude =
     `geopotential height_m`, mixing ratio supplied directly (`mixing ratio_g/kg` → `w`,
     ÷1000), falling back to the ISA tier above the sounding's own top. Flagged sizing note: ISA
     itself is still uncoded, so this adapter's implementation ticket must either build a
     minimal troposphere-only ISA alongside it or ship a narrower interim fallback — not
     resolved in this spec, left explicit for that ticket.
   - **Projected tier (GFS/HRRR) — stays `\restodo`, deferred.** No launch date or forecast
     product was supplied; nothing to build against yet.

No new blocker was found while reading the supplied CSV — its shape (per-second telemetry, not
the classic fixed-width sounding page) is noted above as a real difference from what the name
"Wyoming sounding" might otherwise suggest, but it does not block the adapter task as scoped.

---

## 8. Classification of every remaining `\notsim` item (fresh pass, post RP-NED-01..06)

Re-read `gravity.tex`, `mass.tex`, `thrust.tex`, `aerodynamics.tex`, `atmosphere.tex` directly
against their current text (not from memory) and classified every `\notsim` marker. Correction
to this ticket's own earlier framing: `\notsim` means "not yet coded," a backlog fact
(`preamble.tex` line 25: "`\notsim` states a *fact* about the simulator as it stands... nothing
is owed by it" — it is the *implementation-status* marker, not a *todo*; `\restodo`/`\simtodo`
are the todos). It is **not** a "permanently out of scope" marker, and §§1-7 above should not be
read as having claimed otherwise anywhere they cited one. The project's actual scope gate is the
standing D7 decision (M1 point-mass only; 2D/3D/attitude-dependent physics deferred until asked)
plus genuine non-DOF blockers (missing data, no consumer) — which is exactly the a/b/c split
below.

### Excluded from the a/b/c triage (not "not-yet-coded" items)

Six markers found during this pass are **stale or otherwise don't describe a backlog item** —
listed here for completeness, not touched by this ticket (out of the scope the coordinator set
for Fix 1/Fix 2 this round):

| File | Item | Why excluded |
|---|---|---|
| `gravity.tex:116` | Numerical field | Explicitly **declined**, not deferred — "no adapter is expected." Not a backlog item at all. |
| `mass.tex:10` | Mass over time (two-level identity) | Already coded; the marker describes a *fidelity* simplification ("collapsed... at the outer level only"), not missing code. |
| `aerodynamics.tex:4` | Section-level umbrella | Partially stale: "nothing in this section is coded" is false (`linearized.py`/`tabulated.py`/`barrowman.py` exist); "the atmosphere... models it would consume are read by no run" is still true. Same staleness class QA flagged as out-of-scope for RP-NED-06 (citation-only ticket). |
| `aerodynamics.tex:117` | Linearized coefficients heading | Stale — `linearized.py` exists, tested. QA's own RP-NED-06 note flags this as pre-existing, not introduced by this stage, future documentation pass. |
| `aerodynamics.tex:147` | Barrowman/geometric heading | Stale — `barrowman.py` exists, tested. Same QA note as above. |
| `atmosphere.tex:112` | Humidity thermo closure | Partially stale: the virtual-temperature *correction itself* is now coded (`wyoming_sounding.py` applies it); the *general* p/ρ/T closure-without-humidity reasoning this marker gives is still accurate for the Constant/ISA tiers specifically. Mixed state, not a clean "not coded." |
| `atmosphere.tex:~170` | Speed of sound | Stale — `isa.py` computes `speed_of_sound` now (`AtmosphereState.speed_of_sound`). |

**Not flagged by QA, noticed during this pass, also not fixed (out of this round's scope):**
`mass.tex`'s CoM-vector equation (`model:mass:cm`, `r_m(t)`/`x_m(t)`) carries **no `\notsim`
marker at all** — per the macro's own silence rule ("a submodel with no `\notsim` under its
heading is implemented and exercised by a run"), that reads as a claim it is built and used.
No code computes `r_m(t)`/`x_m(t)` anywhere (`LinearBurnMass` returns only `flow_rate(t)`). This
looks like a *missing* marker rather than a *stale* one — a different defect class from
everything else in this report — flagged for awareness, not corrected here (outside "classify
existing markers," the scope the coordinator set for this pass).

### The a/b/c table

| File:line | Item | Current `\notsim` text (verbatim) | Category | Reasoning |
|---|---|---|---|---|
| `gravity.tex:29` | Radial (inverse-square) magnitude | "derived here, not coded -- constant magnitude above is the only entry the simulator has." | **(c)** | Needs Earth-centred radial position `r = R_E + h`; M1's point layout carries no Earth-relative position at all (no lat/lon/ECEF anywhere in `point_state()`, confirmed architecture-stage2 §19). A frame-representation gap, not a DOF gap. |
| `gravity.tex:45` | Oblateness (J2) magnitude | "derived here, not coded, and behind the radial entry it refines." | **(c)** | Same blocker as above — refines the radial entry, inherits its position-representation gap. |
| `gravity.tex:75` | Radial direction | "not coded, and not usable alone: it pairs with the radial magnitude, also not coded." | **(c)** | Same blocker — pairs with the radial magnitude above. |
| `gravity.tex:87` | Ellipsoidal (geodetic vertical) direction | "derived here, not coded." | **(c)** | Needs geodetic lat/lon, same class of position-representation gap. |
| `mass.tex:83` | Scalar inertia `I_yy(t)` | "not coded, and with no consumer: no run integrates a moment equation." | **(a)** | Explicit by its own text — needs M2's pitch moment equation. |
| `mass.tex:109` | Tensor inertia `I(t)` | "not coded, and with no consumer: no run integrates a moment equation." | **(a)** | Same, for M3's full moment equation. |
| `thrust.tex:38` | Ambient-pressure correction | "not coded: the curve is used at the pressure it was measured at, and no simulated run reads an air state at all." | **(b)** | Stated reason now false — ISA/Wyoming adapters supply `ambient_pressure`. `ThrustModel.thrust(t, ambient_pressure)` **already has this parameter** — no protocol change needed. Self-contained new adapter (e.g. `thrust/pressure_corrected.py`, formula `T(p_a)=T_meas(p_{a,0})+A_e(p_{a,0}-p_a)`) + wiring `simulations/flight.py` to pass a real `ambient_pressure` (currently nothing does). |
| `thrust.tex:53` | Thrust-curve-coupled depletion | "...the constant-flow-rate model below is coded and runs every flight, the thrust-curve-coupled one is not." | **(b)** | Pure function of `t`/`T(t)` — no DOF needed. **Needs a protocol change**: `MassModel.flow_rate(t)` would have to become `flow_rate(t, thrust)` (ṁ=T(t)/(g0·Isp) depends on `T(t)`, not `t` alone) — note this explicitly for whoever picks it up, same shape as the `AtmosphereState` extension earlier. Also needs a real tabulated-thrust-curve `ThrustModel` (not yet built; `ConstantThrust` is constant-only). |
| `thrust.tex:129` | Propellant's own inertia (grain) | "not coded: no run has an inertia to assemble this into." | **(a)** | Chained directly to `mass.tex`'s two (a) items above. |
| `thrust.tex:170` | Thrust direction (gimbal) | "not coded: the one dynamics model in the simulator is the point mass, which carries no attitude for a gimbal angle to act on." | **(a)** | Explicit by its own text. |
| `thrust.tex:187` | Thrust vector noise | "not coded: no run samples a direction-noise process..." | **(a)** | Perturbs the direction from the item above — same gate. |
| `thrust.tex:228` | Multiple motors | "...a multi-motor moment is not expressible in the point-mass model at all -- a point mass cannot feel a moment." | **(a)** | Explicit by its own text. |
| `aerodynamics.tex:137` | Zero-drag hard-wiring in the RHS | "not coded: today's run is this case's own further degenerate case, $C_X = 0$ too, hard-wired into the right-hand side..." | **(b)** | M1's own zero-AoA invariant makes `LinearizedAero`'s constant-`C_X0` branch directly usable as-is. Self-contained, **no protocol change** (`FlowState`/`AeroCoefficients`/`AtmosphereModel` already fit) — wire `dynamics/forces.py::drag_force` + `LinearizedAero.coefficients(FlowState(mach=..., angle_of_attack=0))` into `rhs_point.py`'s drag callable, fed by atmosphere density, replacing `simulations/flight.py`'s hard-coded `drag=lambda t, v: 0.0`. |
| `aerodynamics.tex:170` | Coefficients from CFD | "neither coded nor derived, and blocked on data rather than on work." | **(c)** | By its own text — blocked on an actual CFD run or wind-tunnel measurement, not on code; `tabulated.py`'s interpolation engine already exists and works for whatever table is supplied. |
| `aerodynamics.tex:227` | Damping coefficients | "not coded, and with no place to enter until a moment equation runs." | **(a)** | Explicit by its own text — M2 moment equation. |
| `atmosphere.tex:97` | Projected data (GFS/HRRR) | "neither coded nor derived -- no forecast product chosen yet..." | **(c)** | Per the earlier decision (§6.3/6.4/§"Decisions" item 3): blocked on a real launch date/forecast product the user has not supplied — explicitly deferred, not a code-difficulty question. |
| `atmosphere.tex:190` | Viscosity | "derived here, not coded, and with no consumer anywhere in the report either." | **(c)** | Per the earlier §6.2 non-decision: no current or planned Reynolds-dependent coefficient model. Blocked on demand, not on code. |
| `atmosphere.tex:239` | Wind, nonzero constant | "the zero case is coded, a nonzero constant is not, and neither is read by any run: the point-mass model has no incidence for a wind to disturb." | **(a)** | M1 has zero angle-of-attack *by construction* — wind has no physical consumer until a model with real incidence exists (M2+ pitch-plane aero). Trivial to code, pointless to wire before then. |
| `atmosphere.tex:243` | Wind, analytical (power-law) | "derived here, not coded." | **(a)** | Same consumer-gating as the line above. |
| `atmosphere.tex:289` | Wind, real data | "neither coded nor derived -- no data source chosen yet..." | **(a)** | Same consumer-gating (primary); also has its own data-source blocker (secondary, (c)-flavored) once M2+ exists. |
| `atmosphere.tex:301` | Wind, vector field | "neither coded nor derived, and not yet established as worth either..." | **(a)** | Same consumer-gating (primary); also an open "is this even worth it" question (secondary). |

**Tally: (a) 11, (b) 3, (c) 7** — of 28 non-excluded markers (31 total `\notsim` occurrences
across the 5 files, minus the 3 atmosphere ones Fix 2 already resolved to "coded but
run-unexercised," which are no longer "not-coded" items at all).

**For the developer, concretely — the 3 (b) items, in order of how self-contained they are:**
1. **Aerodynamics zero-drag wiring** (`aerodynamics.tex:137`) — no protocol change, pure wiring.
2. **Thrust ambient-pressure correction** (`thrust.tex:38`) — no protocol change, new adapter +
   wiring a real `ambient_pressure` through `simulations/flight.py`.
3. **Thrust-curve-coupled depletion** (`thrust.tex:53`) — needs a `MassModel.flow_rate` signature
   change (`t` → `t, thrust`) plus a new tabulated-thrust-curve `ThrustModel`; the most involved
   of the three.
