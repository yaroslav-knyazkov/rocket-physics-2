## Кратко (RU)

- QA по стадии 2 (RP-013..RP-016) пройдено. **Статус: PASS с 1 minor-дефектом.** Переименование
  Vehicle->Rocket полное (ноль посторонних совпадений). DOF-диспетчер (RP-015) корректно пробрасывает
  `rhs_factory` в `run_flight` — исторический баг (незабытый factory) не воспроизводится; независимо
  подтверждено `resolve_dynamics("planar"/"6dof")` НЕ падает сам, падает только вызов фабрики, с
  правильными именами M2/M3 в сообщении. Гравитация (RP-014): `CompositeGravity` делегирует оба
  метода корректно; старая плоская схема `[environment.gravity]` отклоняется pydantic'ом; неизвестное
  имя модели (`"radial"`) проходит валидацию схемы (намеренно — `api.validate()` не передаёт
  `known_names` context, так было и в стадии 1) и падает позже с понятным `ConfigError` при
  резолюции в реестре — это соответствует §17 архитектуры (резолюция на этапе "resolution", не
  "validation"), а не её нарушение. Аэродинамика (RP-016): `barrowman_coefficients` независимо
  пересчитан вручную — совпадает; `barrowman` не зарегистрирован и не достижим через
  `api.list_models`; `rhs_point.py` байт-в-байт не менялся с RP-008, `forces.py` трогали только в
  докстринге (не поведение).
- **Единственный найденный дефект (minor, regression этой стадии):** `simulations/flight.py`'s
  собственный докстринг модуля (строки ~31-34) до сих пор утверждает "No aerodynamics adapter is
  registered" — это стало ложным после RP-016 (`linearized`/`tabulated` зарегистрированы).
  `dynamics/forces.py` получил идентичную правку в этом же коммите (RP-015+RP-016, "orchestrator
  fixes after both landed"), но `flight.py` — нет. Не влияет на поведение (drag действительно
  всегда 0), только на точность документации.
- Полный прогон: `pytest` (314 passed), `ruff check`/`ruff format --check` чисто,
  `test_model_docs.py`/`test_layering.py`/`test_package_structure.py` (68 passed). Никаких новых
  тестовых файлов не добавлено этим QA-проходом — все проверки были выполнены как одноразовые
  Python-скрипты (см. ниже, "Diagnostic scripts, not kept"), потому что всё, что требовалось
  регрессионно закрепить, уже покрыто тестами разработчика с запасом (особенно spy-тест на
  `make_planar_rhs` в `test_flight.py`).
- Замечено окружение: сообщения об ошибках с `§` (non-ASCII) при пайпинге `uv run python -c "..."`
  через Bash-обёртку (`rtk`) на Windows иногда дают пустой stdout без traceback — не дефект продукта,
  но ловушка для будущих QA-проходов; лечится редиректом в файл или `PYTHONUTF8=1` + явным флашем.
  Стоит зафиксировать в CLAUDE.md «Профиль проекта» как ловушку окружения.

## Status: PASS (1 minor defect, no blockers/majors)

Scope: RP-013 (Vehicle->Rocket rename + `reference_diameter`), RP-014 (gravity magnitude x
direction schema), RP-015 (DOF-switch dispatcher scaffold), RP-016 (aerodynamics scaffold:
linearized/tabulated/barrowman). Spec: `architecture-stage2.md` §15-§23, `task-stage2.md`.

All exploratory probes below were one-shot diagnostic Python scripts run via `uv run python`,
not added as permanent test files — the developer's own test suite (`tests/unit/dynamics/
test_select.py`, `tests/unit/simulations/test_flight.py`'s two planar regression tests,
`tests/unit/models/test_gravity_composite.py`, `tests/unit/models/test_aerodynamics_barrowman.py`,
etc.) already covers every scenario below as a committed regression test with equal or better
precision, so duplicating them as new test files would be redundant. No new test files added.

---

### 1. Rename completeness (RP-013) -- PASS

`rg -n "\bVehicle\b|vehicle\.py" src/ tests/` -> exactly one hit:
`src/rocket_physics/config/rocket.py:2` -- the module docstring's own historical note ("renamed
from `Vehicle` 2026-12-04..."), which is the one explicitly-sanctioned exception. Zero hits
anywhere else in `src/`/`tests/`.

`architecture-stage2.md` itself: `rg -n "\bVehicle\b"` returns 27 hits, all inside §15's
historical "rename blast radius" narrative, §21's "D1" column, and §22 D1's resolution/
comparison table -- i.e. deliberate historical/decision-record prose, never a live code snippet
presented as current. No drift found.

### 2. DOF-switch scaffold (RP-015) -- PASS, including the specific regression this ticket exists for

- `resolve_dynamics("planar", d=3)` / `("6dof", d=3)`: confirmed **do not raise** themselves;
  return `(layout, factory)` with `layout.kind` set correctly and `factory is make_planar_rhs` /
  `make_6dof_rhs` (read `dynamics/select.py` -- the `layout.kind` guard lives inside the two stub
  RHS files, not duplicated in `select.py`, exactly as the ticket specifies).
- Built a `Scenario` from the demo fixture with `dynamics="planar"` and `"6dof"` and ran each
  through `run_flight_from_scenario` (via `api.run_simulation("flight", ...)`): both raised
  `ModelError` naming the correct deferred model and dynamics value in the message (`"dynamics=
  'planar' (M2) is not implemented yet..."` / `"...'6dof' (M3)..."`) -- not a generic error, not a
  silent point-mass run. This independently reproduces what `test_run_flight_from_scenario_
  raises_model_error_for_dynamics_planar` and its sibling spy test
  (`test_run_flight_from_scenario_actually_invokes_the_resolved_rhs_factory`,
  `tests/unit/simulations/test_flight.py` lines 204-247) already assert -- the spy test in
  particular is a well-targeted regression test for exactly the historical bug ("resolved factory
  not forwarded into `run_flight`"): it monkeypatches `dynamics.select.make_planar_rhs` and
  asserts it was actually called, which would fail if the bug recurred (the fallback
  `make_point_mass_rhs` would raise a *different*, misleading `ModelError` by coincidence,
  masking the regression from a bare `pytest.raises(ModelError)`).
- `run_flight_from_scenario`'s "point" path: confirmed unchanged by tracing `git log` for
  `dynamics/rhs_point.py` -- no commits since RP-008 (`cc48e54`), i.e. truly byte-identical, not
  just behaviourally unchanged. `tests/analytic/` + `tests/unit/dynamics/` + `tests/unit/
  simulations/` (60 tests) all green.

### 3. Gravity composability (RP-014) -- PASS

- Built `CompositeGravity(ConstantGravityMagnitude(...), FlatEarthDirection(...))` by hand;
  `.magnitude([0, 1000])` -> `[9.80665, 9.80665]`, `.direction([0,0,0])` -> `[0, 0, -1]`. Both
  delegate correctly.
- Unregistered gravity-direction name (`"radial"`): **validates successfully** at the
  `api.validate()` schema-validation step (expected -- `api.validate()` never passes a
  `known_names` context, same as stage 1's existing, pre-existing-and-unchanged design; the
  `ModelSelection._check_known_name` validator is a no-op without a supplied context,
  `config/selection.py` lines 34-37), then fails with `ConfigError: no model registered for
  gravity_direction.'radial'` the moment `run_flight_from_scenario` calls `registry.get(...)` --
  exactly the behaviour §17 designs ("selecting them must fail at config *resolution* time...").
  **Note for whoever wrote this QA task's checklist:** the checklist phrased this as "fails at
  config-validation time" -- the actual, and architecturally intended, failure point is
  config-*resolution* time (inside `run_flight_from_scenario`/`registry.get`), one step later.
  This is not a defect; it is §17's explicit, deliberate design (quoted above), carried over
  unchanged from stage 1's `ConfigError`-on-unregistered-name mechanism. Flagging only so the
  discrepancy between the task wording and the (correct) implementation isn't mistaken for a bug
  by a future reader of this report.
- Old flat `[environment.gravity]` shape (`{name=..., params=...}` directly, no `magnitude`/
  `direction` keys): rejected by `api.validate()` with `ConfigError` (`pydantic.ValidationError`
  wrapped, per `config/_base.py`), 2 "Field required" errors for `gravity.magnitude` and
  `gravity.direction` -- confirmed it does **not** silently half-construct.
- `Environment.gravity` missing only `magnitude`, or only `direction`: each independently
  rejected with a single, clearly-labelled "Field required" `ConfigError` -- not a partial
  construction, not a generic pydantic leak (the package's own `ConfigModel.validate()` wraps
  `pydantic.ValidationError` into `ConfigError` unconditionally, confirmed by reading
  `config/_base.py`).

### 4. Aerodynamics scaffold isolation (RP-016) -- PASS

- `git log` for `dynamics/rhs_point.py`: **zero commits since RP-008** -- genuinely untouched,
  not merely unchanged in effect.
- `dynamics/forces.py`: **was** touched by the RP-015+RP-016 landing commit (`e110ad5`), but only
  its two docstrings (updated "no aerodynamics adapter exists yet" -> "aerodynamics adapters exist
  since RP-016... but are not wired into any RHS yet"). No functional/behavioural line changed
  (confirmed via `git show e110ad5 -- dynamics/forces.py`: +7/-5, both hunks are comment text
  only). Ticket's own "Done when" says "byte-identical" -- technically not met for `forces.py`
  (it *is* byte-identical for `rhs_point.py`), but the deviation is a documentation-accuracy fix,
  not a functional one, and the orchestrator's own commit message discloses it explicitly as an
  intentional fix. Noting as a **technicality, not a defect** -- see Defect D1 below for the one
  related *actual* documentation gap this same cleanup pass missed.
- `barrowman_coefficients` reachability: `api.list_models("aerodynamics")` -> `["linearized",
  "tabulated"]` only; `api.list_models()` (no filter) also contains no `"barrowman"` entry at
  any family. Confirmed unregistered per §22 D3, as intended.
- `LinearizedAero` sign convention: cross-checked against `aerodynamics.tex` lines 158-170
  (`C_Z` transverse, `C_X` axial, "axial coefficient... constant to first order") and lines
  201-209 (`N = q_bar * S_ref * C_Z`, confirming `C_Z`'s sign is the one "older treatments"/normal-
  force convention uses). The code's `drag <- C_X` (axial), `lift <- C_Z` (transverse) mapping,
  documented in `LinearizedAero.coefficients`'s own one-line docstring, is physically sensible and
  internally consistent with the LaTeX source it cites.
- `barrowman_coefficients` independently re-derived by hand for the fin-only fixture
  (`N=4, s=0.05, c_r=0.08, c_t=0.04, l_m=0.02, r_t=0.025, d_ref=0.05`): computed
  `K_fb=1.3333...`, slope `10.385770250776277` externally in a standalone script against the
  LaTeX formula (lines 257-263) -- matches the code's output and the test's hand-worked comment
  exactly (not just internally self-consistent with the test file, which would be circular).

### 5. Config-level edge cases (all four tickets) -- PASS

- `Rocket` missing `reference_diameter`: `ConfigError`, single "Field required" error, clear.
- `Rocket.reference_diameter` <= 0 (`-0.01`, `0.0`): both rejected with `ConfigError`
  ("Input should be greater than 0"), confirming the `pydantic.Field(gt=0.0)` constraint is live.
- `Environment.gravity` with only one of `magnitude`/`direction`: see §3 above -- both directions
  of the omission tested, both rejected cleanly.
- Every malformed-TOML variant tried (old flat gravity, missing `reference_diameter`, missing
  gravity half, out-of-range `reference_diameter`, unregistered gravity-direction name) surfaced
  as `rocket_physics.errors.ConfigError` and nothing else -- no raw `pydantic.ValidationError`
  observed to leak past `api.validate()`, confirming the package's "no pydantic-specific exception
  leaks past config/" rule holds for every case this pass tried.

### 6. Cross-check of `architecture-stage2.md`'s claims against real code -- 1 defect found (see D1)

- Adapter class names (`ConstantGravityMagnitude`, `FlatEarthDirection`, `CompositeGravity`,
  `LinearizedAero`, `TabulatedAero`): all match the doc's sketches exactly, including constructor
  signatures and method names.
- Registry family names (`gravity_magnitude`, `gravity_direction`, `aerodynamics`): match; the
  locked-count test (`test_register_builtin_adapters_populates_exactly_the_seven_builtin_ones`)
  enumerates exactly the 7-entry set §21/§22 predicts, no more, no less.
- "M1 consumes neither aero nor gravity-direction" (§17/§18's central claim): verified directly
  by reading `simulations/flight.py` and grepping for `.direction(`/`aero` usage inside it and
  `dynamics/rhs_point.py`/`forces.py` -- `gravity_adapter.direction` is never called anywhere in
  the M1 call path; `Rocket.aero` is validated but never resolved against the registry; `drag=
  lambda t, v: 0.0` is still hard-wired. Claim holds exactly as documented.
- **Defect found (D1, minor):** `simulations/flight.py`'s own module docstring (lines ~31-34)
  still reads "No aerodynamics adapter is registered (`models/README.md`: 'none yet')" -- this
  became **false** the moment RP-016 registered `("aerodynamics", "linearized")` and
  `("aerodynamics", "tabulated")`, and `models/README.md`'s own Aerodynamics row was correctly
  updated by RP-016 to no longer say "none yet" (confirmed by reading it -- it now names
  `linearized.py`/`tabulated.py` explicitly). The *behaviour* described (drag always zero,
  `Rocket.aero` never resolved) is still 100% correct -- only the stated *reason* ("no adapter is
  registered") is now wrong; an adapter is registered, it is simply not wired into any RHS. The
  near-identical claim in `dynamics/forces.py` was correctly updated in the very same landing
  commit (`e110ad5`, "Orchestrator fixes after both landed" list), which makes this an
  inconsistent, partial fix rather than an oversight nobody caught -- the same cleanup pass fixed
  one of the two near-duplicate claims and missed its sibling three files away.

### 7. Full suite as final confirmation -- PASS

- `uv run pytest` (default markers): **314 passed**, matches the orchestrator's own count exactly,
  no drift between this pass and the orchestrator's pre-check.
- `uv run ruff check .`: all checks passed. `uv run ruff format --check .`: 126 files already
  formatted, clean.
- `uv run pytest tests/test_model_docs.py tests/test_layering.py tests/test_package_structure.py`:
  68 passed.
- Targeted re-run of every ticket's own module scope (`tests/unit/config/`, `tests/unit/types/
  test_simulation_result.py`, `tests/unit/models/`, `tests/unit/simulations/`, `tests/unit/
  dynamics/`, `tests/analytic/`): 149 + 60 = all green, no partial/flaky results across two
  separate runs.

---

## Defect list

### D1 -- `simulations/flight.py` module docstring: stale "no aerodynamics adapter is registered" claim

- **Severity:** minor (documentation drift, no behavioural impact -- the actual runtime behaviour,
  drag always zero and `Rocket.aero` never resolved, is unaffected and correct).
- **Ticket/file:** RP-016 (`src/rocket_physics/simulations/flight.py`, module docstring, the
  "Drag is always zero" bullet, approx. lines 31-34). Also present, less prominently, in the
  inline comment at line 246 (`drag=lambda t, v: 0.0,  # no aerodynamics adapter exists yet, see
  module docstring`), which inherits the same staleness since it points back at the stale bullet.
- **New defect this stage, not a regression:** the claim was true when RP-008 wrote it and
  remained true through RP-014; RP-016 is what made it false by registering the two aero
  adapters, and RP-016's own landing commit fixed the identical claim in `dynamics/forces.py` but
  missed this one in `simulations/flight.py`.
- **Repro:** `rg -n "No aerodynamics adapter is registered" src/rocket_physics/simulations/
  flight.py` -- hits line ~31. Compare against `src/rocket_physics/models/README.md`'s
  Aerodynamics row (updated by RP-016, no longer says "none yet") or
  `api.list_models("aerodynamics")` (returns `["linearized", "tabulated"]`, not `[]`) to see the
  claim is false against the current registry state.
- **Suggested fix (for the developer, not applied by QA):** mirror the exact wording
  `dynamics/forces.py` already received in the same commit -- "aerodynamics adapters exist since
  RP-016 (`models/aerodynamics/linearized.py`, `tabulated.py`) but are not wired into any RHS yet."
