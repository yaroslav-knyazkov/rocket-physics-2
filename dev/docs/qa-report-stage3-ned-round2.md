<!-- STATUS: in-progress -->

## Кратко (RU)

- Round 2 независимой QA-проверки покрывает коммиты RP-NED-07, RP-NED-08, RP-NED-09 (после round 1 — RP-NED-01..06, GO/0 blockers).
- Код (протокол `MassModel.flow_rate`, новые адаптеры `PressureCorrectedThrust`/`ThrustCurve`/`FromCurveMass`, wiring аэродинамики/drag в M1 RHS) — проверен вручную построчно и формулами, дефектов не найдено. Полный набор тестов (366), `test_model_docs.py` (19), ruff, mypy — чисто (1 известная unrelated ошибка mypy в `barrowman.py`, как и раньше).
- Найдено 2 **major** и 1 **minor** дефекта — все в LaTeX-документации (`\notsim`-маркеры), не в коде: RP-NED-08 и RP-NED-09 добавили реальную функциональность (drag wiring, pressure-correction, thrust-curve depletion), но не обновили соответствующие `\notsim`-маркеры в `aerodynamics.tex`/`thrust.tex`, хотя RP-NED-07 буквально за один коммит до этого установил правильный паттерн исправления такой же проблемы в `atmosphere.tex`.
- Дефекты не влияют на поведение симуляции и не блокируют тесты/гейты — это чисто документационный долг.
- **Итог: GO** на слияние `wt/stage3-ned` в `main`. Рекомендуется короткий follow-up тикет на 3 латех-правки ниже, но он не блокирует этот merge.

# QA Report — stage3-ned round 2 (RP-NED-07..09)

Independent verification of commits RP-NED-07, RP-NED-08, RP-NED-09 in worktree `wt/stage3-ned`.
Round 1 (RP-NED-01..06) already passed with GO/0 blockers (`dev/docs/qa-report-stage3-ned.md`) —
not re-verified here except where it interacts with these three tickets.

Worktree: `D:/Projects - Ongoing/rocket-physics-2-worktrees/stage3-ned`

---

## RP-NED-07 — latex corrections, model-inventory, conventions

**`dev/docs/latex/appendix/model-inventory.tex`** — read in full. Reads as a coherent,
complete `\restodo` instruction, not a half-finished edit: explicitly names the 5 active
families (gravity, atmosphere, aerodynamics, thrust, mass), demotes wind to an atmosphere
subsection (`family="wind"` in the registry noted as "implementation convenience only"), and
marks actuation/sensors as reserved with "zero entries" in `models/registry.py`.

Cross-checked against `src/rocket_physics/models/registry.py` (153 lines) and
`src/rocket_physics/models/{actuation,sensors}/__init__.py`:
- `actuation/` and `sensors/` packages contain only `__init__.py` — zero adapter code, zero
  registry entries. Claim confirmed true.
- `wind` does have its own `family="wind"` registry entry (`ZeroWind`). Claim confirmed true.
- `mass` has **zero** registry entries (no `family="mass"` anywhere in `registry.py`), yet the
  text still counts it as one of the 5 "active" families. Verified this is *not* a
  contradiction: unlike actuation/sensors (no code at all), mass has real adapter classes
  (`LinearBurnMass`, and now `FromCurveMass`) that `simulations/flight.py` instantiates
  *directly*, bypassing the registry by design (same documented pattern as thrust-curve
  selection — `Motor` has no `ModelSelection` field for mass or thrust). "Active" here tracks
  "has code exercised by a run," not "has a registry entry" — consistent with the text's own
  framing. No defect.

**`dev/docs/latex/models/atmosphere.tex`** — the three `\notsim` markers RP-NED-07 touched
(Constant line 30, ISA line 45, Experimental/Wyoming line 75) were correctly changed to "coded
... but exercised by no run" *at the time of this commit* (commit order: RP-NED-07 lands
before RP-NED-08). **This claim is now stale for the Constant tier** — see RP-NED-08 section
below, this is the single most important finding of this round.

**`dev/docs/latex/appendix/conventions.tex`** — the `\restodo` at line 30 no longer claims
`R(q)` is undefined; it now only lists "the transforms between the rocket frame, the ground
(NED) frame and the launch-rail frame" as still owed (a different, narrower claim: frame
*transforms*, not the rotation primitive itself). Verified `src/rocket_physics/dynamics/
attitude.py` is real, substantive code (67 lines): `rotation_matrix(q)` builds `R(q)` via
`scipy.spatial.transform.Rotation` with an explicit, documented scalar-first↔scalar-last
reindex, plus a `rotate_rocket_to_ned` convenience wrapper. Not a stub. The `\restodo` removal
is accurate.

**`dev/docs/architecture-stage3-ned.md` §8 classification** — spot-checked 4 rows against the
live latex text:
- `thrust.tex:38` (ambient-pressure correction) — verbatim text in the table matches the file
  exactly (checked `thrust.tex` lines 37-39). Category (b) reasoning correct.
- `thrust.tex:53` (thrust-curve-coupled depletion) — verbatim text matches (`thrust.tex` lines
  52-56). Category (b) reasoning correct.
- `aerodynamics.tex:137` (zero-drag hard-wiring) — verbatim text matched at classification
  time. **However, this row is itself now stale** as a planning artifact once RP-NED-08 landed
  — see finding D1 below. Not a defect in §8 itself (§8 is explicitly a snapshot "post
  RP-NED-01..06," i.e. before RP-NED-08/09 did the work it describes), but worth flagging since
  a reader skimming §8 today would not know items (b) are now fully or partially done.
- `gravity.tex:29` (radial magnitude, category (c)) — verified against `gravity.tex`: no
  Earth-relative position representation exists in `point_state()`, consistent with the
  reasoning given.

No defects in RP-NED-07's own diff. The problem is what happened to its work in the two
commits immediately after it (below).

---

## RP-NED-08 — aerodynamics/drag wiring into M1 RHS

**Code correctness — confirmed correct.**
- `dynamics/forces.py::drag_force`: `D = 0.5 * rho * V^2 * A_ref * Cd` — matches `q_bar *
  S_ref * C_X0` with `q_bar = 0.5*rho*v^2`, exactly as expected.
- `simulations/flight.py::_aero_drag_from_models`: resolves `Environment.atmosphere` +
  `Rocket.aero` via the registry, calls `atmosphere.state(altitude)` then
  `aero.coefficients(FlowState(mach=..., angle_of_attack=0.0), ...)`, feeds `coefficients.drag`
  into `drag_force`. `angle_of_attack=0.0` is exact for M1 (zero-AoA by construction, not an
  approximation). Mach falls back to `NaN` (not `0.0`) when `speed_of_sound` is `None` — a
  deliberate loud-failure choice, inert today since `LinearizedAero`'s constant-`C_X0` branch
  never reads `mach`.
- `models/aerodynamics/linearized.py::LinearizedAero.coefficients`: `drag = c_x0` (constant),
  independent of `mach`/`alpha` for this branch. Composed formula checked against the 3 new
  unit tests in `test_flight.py` (`test_aero_drag_from_models_matches_the_hand_computed_dynamic_
  pressure_formula`, zero-speed, ensemble broadcast) — hand-recomputed, matches.

**Documented gap ("exact today since ConstantAtmosphere is altitude-invariant") — verified
true.** `models/atmosphere/constant.py::ConstantAtmosphere.state()` ignores its `altitude`
argument entirely and always returns the configured constant density. `models/registry.py`
registers only `family="atmosphere", name="constant"` — ISA and Wyoming are **not** registered
(confirmed: no `"isa"` or `"wyoming*"` entries anywhere in `register_builtin_adapters`), so no
`Scenario` can select them today. The claim "the only atmosphere adapter actually registered
today" is accurate, and the gap description is honest about becoming a real approximation once
that changes.

**Existing-test regression check — none found.** `tests/data/demo_rocket.toml` already
contained `aero.params.c_x0 = 0.3` before this wiring (present, previously inert). Searched all
4 files that reference this fixture (`test_scenario.py`, `test_aerodynamics_barrowman.py`,
`test_flight.py`, `test_api.py`) for golden/exact numeric assertions that a newly-nonzero drag
could break — none exist; all assertions are structural (`isinstance`, `>= 0.0`, round-trip,
JSON-safety) or explicitly comparative (`test_run_flight_from_scenario_decelerates_more_with_
nonzero_drag_than_without`, added by this ticket itself). No silent regression.

**Finding D1 (major) — `dev/docs/latex/models/atmosphere.tex` line 30's `\notsim` marker for
the Constant tier is now false.** Quote: *"coded, and the only entry in this family that is --
but exercised by no run: the point-mass model zeroes drag, so no simulated flight reads an air
state."* This was true when RP-NED-07 wrote it. RP-NED-08, the very next commit, replaced the
hard-coded `drag=lambda t, v: 0.0` with `_aero_drag_from_models`, which calls `atmosphere.state(
altitude)` on **every** `run_flight_from_scenario` call using the default/demo config — proven
by the ticket's own new end-to-end test. The marker's premise ("the point-mass model zeroes
drag") and its conclusion ("no simulated flight reads an air state") are both now false for the
Constant tier specifically. The ISA (line 45) and Wyoming (line 75) markers say "same reasoning
as the Constant tier above" — their own final conclusion ("exercised by no run") still holds,
but for an unrelated reason (they are simply not registered/selectable), not the reason stated.
Nobody updated `atmosphere.tex` after RP-NED-08 landed, even though RP-NED-07 (one commit
earlier) established exactly the right fix pattern for this situation ("coded, tested, but
exercised by no run"). `test_model_docs.py`'s gate does not catch this class of staleness — it
checks `\simtodo`-tagged `eq:` labels against code citations, not the semantic truth of
`\notsim` prose.

**Finding D2 (major) — `dev/docs/latex/models/aerodynamics.tex` line 137's `\notsim` marker is
now fully stale, more severely than D1.** Quote: *"not coded: today's run is this case's own
further degenerate case, $C_X = 0$ too, hard-wired into the right-hand side..."* This is
exactly the feature RP-NED-08 implemented and wired in. Per `model-inventory.tex`'s own stated
methodology ("a submodel with no `\notsim` marker under its heading is implemented and
exercised by a run" — quoted directly in `architecture-stage3-ned.md` §8's own text), this
marker should have been **removed entirely**, not merely reworded — the item is coded, wired,
and exercised by every default run. RP-NED-08's own commit message and code docstrings
correctly describe the new wiring; the corresponding latex marker was simply never touched.

**Finding D3 (minor) — stale test-docstring comment**, not a latex defect but same root cause:
`tests/unit/models/test_aerodynamics_barrowman.py` line 6 still says "M1 doesn't consume aero
at all," which has been false since RP-NED-08. Does not affect test correctness (the test
intentionally uses a local fixture, not `demo_rocket.toml`), purely an inaccurate comment.

**RP-NED-08's own stated QA fixes verified:**
- `dynamics/frames.py` — grepped for "ENU": zero occurrences remain (only "NED"/"ground(NED)").
  Leftover mention genuinely gone.
- `tests/unit/test_constants.py` — the 5 new ISA_* literal-value tests were independently
  hand-checked (not just "code returns what code returns"):
  - `ISA_SEA_LEVEL_TEMPERATURE_K == 288.15` — standard ISO 2533:1975 value. Correct.
  - `ISA_SEA_LEVEL_PRESSURE_PA == 1.013250e5` — standard value (101325 Pa exactly). Correct.
  - `ISA_DRY_AIR_GAS_CONSTANT_J_KG_K == 287.05287` — cross-checked independently via
    `R = p0/(rho0*T0) = 101325/(1.225*288.15)`, using the three other standard-defining
    constants (`p0=101325 Pa`, `rho0=1.225 kg/m3`, `T0=288.15 K`), which reproduces
    `287.05287` to 7 significant figures. (A naive `R*/M0 = 8314.32/28.9644` route gives
    `≈287.0531`, slightly different — both routes rely on independently-rounded standard
    table constants, and the cross-check via `p0/(rho0*T0)` matches the asserted value far more
    precisely, so the asserted value is correct.) Correct, not a defect.
  - `ISA_TROPOSPHERE_LAPSE_RATE_K_M == -0.0065` — matches `atmosphere.tex`'s own cited
    `L = -6.5 K/km`. Correct.
  - `ISA_SPECIFIC_HEAT_RATIO == 1.40` — standard dry-air value (Toronto Aerological Commission
    1948 citation is the conventional historical reference for this exact constant in
    atmosphere modelling literature). Correct.

---

## RP-NED-09 — `MassModel.flow_rate` protocol change + new thrust/mass adapters

**Protocol-change blast radius — checked exhaustively.** Grepped every `.flow_rate(` call
site and every `flow_rate` definition across `src/` and `tests/` (not just the ones the
developer's commit message names):
- Definitions: `MassModel` protocol (`models/protocols.py:115`), `LinearBurnMass.flow_rate`
  (`models/mass/linear_burn.py`), `FromCurveMass.flow_rate` (`models/mass/from_curve.py`) — the
  only two concrete implementers in the codebase.
- Call sites: `dynamics/rhs_point.py:105` calls `mass_flow_rate(t)` with exactly one positional
  argument — the one real production call site, confirmed unchanged and compatible with the
  new `thrust: np.ndarray | None = None` default. `simulations/flight.py` only ever
  instantiates `LinearBurnMass` for `run_flight_from_scenario` (hard-coded, same as before this
  ticket) — `FromCurveMass`/`ThrustCurve`/`PressureCorrectedThrust` are not referenced by
  `flight.py` at all, confirmed by grep. Test call sites (`test_mass_linear_burn.py`,
  `test_mass_from_curve.py`) all correctly use the new two-argument shape where needed.
- No missed call site found. The signature change is genuinely additive/backward-compatible
  (default `None`), and `LinearBurnMass.flow_rate`'s `del thrust` is a legitimate
  intentionally-unused-parameter idiom (matches the project's own established pattern, e.g.
  `FlatEarthDirection.direction` ignoring `position`) — it does not silently swallow anything
  meaningful, since the constant-rate burn's `mdot` genuinely does not depend on `T(t)`.

**`models/mass/from_curve.py::FromCurveMass`** — `flow_rate(t, thrust) = thrust / (g0 * Isp)`
hand-checked against `thrust.tex` lines 90-96 (`mdot(t) = T(t) / (g0 * Isp)`): matches exactly,
including which constant (`STANDARD_GRAVITY_M_S2 = 9.80665`) is used. The `ModelError`-without-
thrust behaviour is genuinely tested, not just claimed:
`test_flow_rate_raises_without_a_thrust_argument` in `test_mass_from_curve.py` calls
`adapter.flow_rate(np.array([0.0, 1.0]))` (no `thrust`) and asserts `pytest.raises(ModelError)`.
A further `test_burnout_mass_matches_the_total_impulse_formula` integrates `flow_rate` over a
fine grid against the closed-form `m_b = m0 - I_tot/(g0*Isp)` triangular-impulse case and
matches to `rel=1e-6`.

**`models/thrust/curve.py::ThrustCurve`** — plain `np.interp(t, time_s, thrust_n)`.
Hand-checked the in-between-node test case: table `(0,0),(1,1000),(2,1000),(3,0)`, queried at
`t=0.5` → linear interpolation between `(0,0)` and `(1,1000)` gives `500.0`; at `t=2.5` →
between `(2,1000)` and `(3,0)` gives `1000 - 0.5*1000 = 500.0`. Matches the test's expected
`[500.0, 500.0]` exactly. Correct.

**`models/thrust/pressure_corrected.py::PressureCorrectedThrust`** — formula
`T = T_meas(p_a,0) + A_e*(p_a,0 - p_a)` hand-checked against `thrust.tex` lines 43-45
(`T(p_a) = T_meas(p_a,0) + A_e(p_a,0 - p_a)`) — matches exactly, **including the sign**: the
implementation computes `measured + nozzle_exit_area * (reference_pressure - ambient)`, i.e.
`+A_e*(p_a,0 - p_a)`, not `-A_e*(p_a,0-p_a)` or `A_e*(p_a - p_a,0)`. `T_meas(p_a,0)` is obtained
by calling the wrapped `base.thrust(t, reference_pressure)` — correct composition, consistent
with `CompositeGravity`'s precedent cited in the module docstring. The zero-correction-at-
reference sanity test (`test_pressure_corrected_thrust_is_zero_correction_at_the_reference_
pressure`) and the literal-formula test at several pressures both hand-verified correct.

**Finding D4 (minor, same class as D1/D2) — `thrust.tex:38` and `thrust.tex:53`'s `\notsim`
markers still say "not coded" even though both items are now coded** (`PressureCorrectedThrust`
and `FromCurveMass`/`ThrustCurve` respectively). RP-NED-09's own commit message is explicit and
honest about this: "both now built, standalone, not wired into flight.py/registry (separate
decision, out of this ticket's scope)." The "exercised by no run" half of each marker's
conclusion remains true (confirmed: neither adapter is referenced anywhere in
`simulations/flight.py` or `models/registry.py`), so this is lower severity than D1/D2 — but
the "not coded" framing is factually wrong, in exactly the shape RP-NED-07 fixed for
`atmosphere.tex` one commit earlier. The correct wording (per RP-NED-07's own established
pattern) would be "coded, tested, but exercised by no run: not wired into `flight.py`/
`registry.py` (separate decision)."

**Project-wide gates, run independently (not trusting reported counts):**
- `uv run pytest -q` → **366 passed**, matches expected count exactly.
- `uv run pytest tests/test_model_docs.py -q` → **19 passed**.
- `uv run ruff check .` → all checks passed.
- `uv run ruff format --check .` → 140 files already formatted, no diffs.
- `uv run mypy src/` → **1 error**, `barrowman.py:90` (`Unsupported operand types for / ("float"
  and "None")`) — same pre-existing, unrelated error flagged in prior QA rounds. No new mypy
  issues introduced by RP-NED-07/08/09.

---

## Defect summary

| ID | File | Severity | Summary |
|---|---|---|---|
| D1 | `dev/docs/latex/models/atmosphere.tex:30` (+ knock-on wording at :45, :75) | **Major** | Constant-tier `\notsim` marker's premise/conclusion ("point-mass model zeroes drag, so no simulated flight reads an air state") is false post-RP-NED-08; ISA/Wyoming markers' "same reasoning" phrasing inherits the broken premise. |
| D2 | `dev/docs/latex/models/aerodynamics.tex:137` | **Major** | Marker describes the zero-drag hard-wiring as "not coded"; it is now coded, wired, and exercised by every default run post-RP-NED-08. Should be removed, not reworded. |
| D3 | `tests/unit/models/test_aerodynamics_barrowman.py:6` | **Minor** | Stale comment "M1 doesn't consume aero at all" — false since RP-NED-08. Cosmetic, does not affect test correctness. |
| D4 | `dev/docs/latex/models/thrust.tex:38` and `:53` | **Minor** | Both markers say "not coded"; both items are now coded (standalone, deliberately unwired per RP-NED-09's own commit message). "Exercised by no run" conclusion still holds; "not coded" framing does not. |

**0 blockers, 2 major, 2 minor.** All four are documentation-only (latex prose / one test
comment); none affect simulation behaviour, none are caught by any existing automated gate
(`test_model_docs.py` checks `\simtodo`/`eq:` label cross-references, not `\notsim` semantic
truth), and none represent new code defects — every formula, protocol change, and wiring point
touched by RP-NED-07/08/09 was hand-verified correct.

## Recommendation

**GO** for landing `wt/stage3-ned` into `main`. No blockers, no code defects, all gates green
and independently reproduced (366/366 tests, 19/19 docs gate, ruff clean, 1 pre-existing
unrelated mypy error only). D1/D2 are worth a short, cheap follow-up latex-only ticket (apply
RP-NED-07's own "coded, tested, but exercised by no run" pattern to `aerodynamics.tex:137`,
remove it entirely per model-inventory's own rule, and refresh the Constant-tier wording in
`atmosphere.tex`); D4 is lower priority, same fix shape for `thrust.tex:38`/`:53`; D3 is a
one-line comment fix. None of the four block this merge.
