# QA Report — Stage 1 (rocket-physics-2)

## Кратко (RU)

Прогон тестов подтверждён лично: **275 passed, 0 failed** (нужно запускать через
`.venv/Scripts/python.exe -m pytest`, не через глобальный Python — там нет `hypothesis`, это
попало в дефекты как замечание к профилю окружения). `ruff check`/`ruff format --check`/`mypy` —
чисто. Layering-тест и блокирующий docs↔code чекер проверены построчно: оба реально ловят то,
что заявлено (CLI-импорт, строка `fx27`, несовпадение `Implements:`/`eq:`-лейблов), чекер сейчас
проходит "по нулям" законно — в `docs/models/*.tex` физика ещё не написана (явно вне скоупа
RP-007/RP-008, пользователь сам пишет вывод уравнений). Физика M1 (гравитационный разворот)
сверена с §5.4.1: аналитический тест использует наклонный угол θ₀=60°, а не только
вертикальный/вырожденный случай — реально проверяет `dθ/dt`; guard на `V→0` проверен и на уровне
RHS (θ̇ держится в нуле), и на уровне интеграции (ignition при V=0, вертикальный апогей).

**Дефекты:** 0 блокирующих, 0 ошибок в коде. Один пробел в тестовом покрытии (major) —
`run_flight_from_scenario`'s логика трансляции Scenario→начальное состояние (θ₀ из
`rail_elevation`, ψ₀ из `rail_azimuth`, mass₀, `rail_length`→`rail_exit_speed`, ошибка на
`kind="named"`) не покрыта прямыми тестами, только случайно-неявно через один happy-path тест
API. Руками проверил поведение — оно корректно, баг не найден, но это ровно тот слой, который
сам тикет называет "judgment calls" и которому нужны явные тесты. Второй — minor: `README.md`
устарел, говорит "api.py не реализован", хотя он реализован и покрыт тестами.

## Scope

Tickets RP-001..RP-008, reported done by developer. Acceptance basis: `dev/docs/task-stage1.md` +
`dev/docs/architecture-stage1.md` (esp. §4 layering, §5.4.1 M1 physics, §8 docs<->code convention).

## 1. Test suite — verified run

- **Environment gotcha (worth flagging for the profile):** the ambient/global Python
  (`C:\Users\KnaZ\AppData\Local\Programs\Python\Python312`, first on `PATH`) has `pytest`/`ruff`/`mypy`
  but **not** `hypothesis` — running `python -m pytest -q` from a bare shell in this worktree fails
  collection (`ModuleNotFoundError: No module named 'hypothesis'` in
  `tests/properties/test_integrator.py`). The project's own `.venv` (created by `uv`) has the full
  dev dependency set installed, including `hypothesis` 6.170.23 and a `rocket_physics-0.1.0` editable
  install. Correct invocation: `.venv/Scripts/python.exe -m pytest -q` (or `uv run pytest`).
  This is an environment/profile gap, not a product defect — flagged in §5 defects list so the
  `/adapt-kit` profile can record the right command before the next agent trips on it.
- Ran the default suite (`addopts` in `pyproject.toml` excludes `perf`/`crosscheck`/`validation`
  markers; no other filtering) with the correct interpreter:
  ```
  .venv/Scripts/python.exe -m pytest -q
  ...........................................................................  [ 26%]
  ...........................................................................  [ 52%]
  ...........................................................................  [ 78%]
  ...........................................................              [100%]
  275 passed in 11.54s
  ```
  **Confirmed: 275 passed, 0 failed, 0 skipped — matches the developer's reported number exactly.**
- ruff/mypy checked below in §2 alongside the layering/docs gates they interact with.

## 2. Static gates (ruff / mypy)

- `.venv/Scripts/python.exe -m ruff check .` → **All checks passed!**
- `.venv/Scripts/python.exe -m ruff format --check .` → **110 files already formatted.**
- `.venv/Scripts/python.exe -m mypy` (`mypy_path=src`, `packages=["rocket_physics"]`) →
  **Success: no issues found in 57 source files.** Note: `pyproject.toml` documents mypy as
  "Advisory at this stage (§10): not wired into any CI gate yet" — matches reality, it is run
  manually, not from any `addopts`/CI hook. Not a defect, just confirming the comment is honest.

## 3. Layering / purity enforcement (`tests/test_layering.py`) — inspected, not just run

Read the full file (453 lines). Structure is the same two-tier pattern used elsewhere in this
suite: synthetic `tmp_path`-fixture unit tests of each detector function, then "real-tree guard"
tests that run the same detector over the actual `src/` tree and assert the violation set is
empty.

Verified by inspection (not by breaking the build, per the task's own instruction) that a
regression really would be caught:

- **A CLI entry point under `src/`:** `test_no_cli_framework_imports_under_src` walks every
  `*.py` under `src/rocket_physics` with `ast.parse` + `ast.walk`, looking for `import
  argparse|click|typer` (top-level or `from`-import) — this is a real AST walk, not a substring
  grep, so it would catch an aliased or dotted import too (same technique is unit-tested directly
  against `tmp_path` fixtures at lines 70-85). `test_no_dunder_main_under_src` separately globs
  for any `__main__.py`. `test_no_console_scripts_in_pyproject` parses `pyproject.toml` itself
  with `tomllib` and asserts `project.scripts`/`project.gui-scripts`/
  `project.entry-points.console_scripts` are all absent — a new console entry point added to
  `pyproject.toml` would fail this test directly, no need to even touch `src/`.
- **An `fx27` string literal under `src/`:** `test_no_project_specific_names_under_src` scans
  every file's raw lowercased text (not just comments/docstrings — anywhere in the file,
  including a bare string literal or identifier) for `fx27`/`cspace`/`euroc`, and separately
  checks the filename itself. The companion
  `test_the_only_directory_referencing_project_names_outside_src_is_tests_validation` extends the
  same scan to all of `tests/` (excluding `tests/validation/` and two explicitly-listed,
  justified exceptions: `tests/tolerances.py` for the `VALIDATION_FX27` tolerance-family
  identifier, and this test file itself, which must spell the banned words to define/test the
  detector — same rationale as "a profanity filter's test suite must contain profanity").
- Both of the above have positive-case unit tests against synthetic fixtures (`tmp_path`)
  confirming the detector itself fires correctly before relying on the real-tree scan.

Also present and correct: the layer-table registration check
(`test_every_top_level_module_actually_under_src_is_registered_in_the_table`, fails loudly via
`UnregisteredModuleError` rather than silently defaulting), the downward-only import direction
check (`test_no_module_under_src_imports_a_higher_layer_than_its_own`), the L0-L4 banned-import
check (pathlib/matplotlib/`rocket_physics.loaders`, including dotted-submodule and dotted-stdlib
forms per two "code review finding" comments), and the module-level purity check (open/print/
`logging.basicConfig`/module-level `numpy.random`, with deliberately tricky fixtures: calls
inside `if`/`try`/class-body vs. inside a function/method, an unrelated `.basicConfig()` method
on an unrelated object). All of these are exercised against the real `src/` tree and currently
pass clean. **Verdict: the layering/purity gate is real, not decorative.**

## 4. Docs↔code checker (`tools/check_model_docs.py` + `tests/test_model_docs.py`) — blocking, verified

- **Confirmed blocking, not advisory.** `tests/test_model_docs.py` carries no `pytestmark` and no
  marker decorator anywhere in the file (grepped for `pytest.mark`/`@pytest.mark` — none found).
  `pyproject.toml`'s `addopts` is `-m 'not perf and not crosscheck and not validation'` — the
  `docs` marker is registered but applied to zero tests (confirmed: the module's own docstring
  states this explicitly, and I independently verified no test in the file uses it). Default
  `pytest` invocation collects and runs
  `test_the_real_docs_models_tree_matches_the_real_src_models_tree` along with everything else —
  it is one of the 275 passing tests in §1's run, not a separately-invoked suite.
- **The checker has real teeth, verified via its own unit tests**, not just by reading the
  implementation: synthetic `tmp_path` fixtures cover all three both-directions assertions —
  an `Implements:` label with no matching doc label (`missing_doc_labels`), a doc `eq:` label
  never cited by code (`undocumented_eq_labels`, correctly suppressed when `\simtodo`-marked), a
  model-family directory under `src/` with no matching `.tex` (`families_missing_docs`) and vice
  versa (`families_missing_code`). Each has both a positive (violation present) and negative
  (clean) case.
- **Clarifying note, not a defect:** right now the real-tree check passes *vacuously* on two of
  the three assertions — there are currently zero `\label{eq:...}` lines and zero `Implements:`
  references anywhere in the repo (grepped both; confirmed zero hits beyond placeholder prose
  like `\texttt{eq:atmosphere:<name>}`, which the checker's regex correctly does not match since
  it requires `\label{eq:...}`, not `\texttt{...}`). This is intentional per RP-007's own ticket
  text ("**Do not write physics content** — the user writes the derivations") and RP-008's module
  docstrings (e.g. `mass/linear_burn.py`: "no `Implements:` line yet"). The
  family-directory-vs-`.tex`-stem assertion *is* currently non-vacuous and passing: 8 model
  families under `src/rocket_physics/models/` (atmosphere, gravity, thrust, wind, mass,
  aerodynamics, actuation, sensors) match exactly 8 stub `.tex` files under `docs/models/`.
  Flagging this only so the "275 passed" number isn't mistaken for the checker having caught
  something non-trivial yet — it hasn't needed to, and will the moment either side gets real
  content.

## 5. M1 physics (RP-008, §5.4.1) — acceptance criteria cross-check

Checked every bullet in the ticket's "Acceptance" list against the actual test that claims to
cover it:

| Acceptance criterion (ticket text) | Test | Verdict |
|---|---|---|
| Vacuum ballistic apogee/apogee-time vs. closed form | `test_vertical_vacuum_ballistic_matches_the_closed_form_apogee_and_apogee_time` (`d=1`, θ≡π/2 implicitly) | covered |
| Second analytic case, `θ₀ < π/2`, exercises `dθ/dt` (the ticket explicitly warns the vertical case alone can't tell a missing `dθ/dt` term apart) | `test_parabolic_vacuum_ballistic_matches_the_closed_form_range_apogee_and_final_theta`, `θ₀ = 60°` (inclined, not 0/90) — asserts range, apogee, **and final θ** against closed forms | covered, and genuinely exercises `dθ/dt` as required — confirmed this is not a degenerate straight-up/down case |
| `V→0` guard: completes without raising/NaN, θ held | Two layers: (a) analytic-level `test_v_to_zero_at_ignition_...`/`test_v_to_zero_at_a_vertical_apogee_...` (asserts `np.all(np.isfinite(...))` over a full integration run); (b) RHS-unit-level `test_theta_dot_is_held_at_zero_when_v_is_exactly_zero` and `test_theta_dot_is_held_below_the_v_eps_threshold_...`, which directly assert `theta_dot == 0.0` at and below the threshold, plus `test_theta_dot_is_not_held_just_above_the_v_eps_threshold` as the negative case | covered — the RHS-unit tests are the ones that actually verify "θ held" (the analytic-level tests only check finiteness, not that θ was held) |
| `N=100` identical members → 100 identical trajectories | `test_n_identical_members_yield_n_identical_trajectories` | covered |
| `d=1,2,3` agree for a purely vertical scenario | `test_d1_d2_d3_agree_on_altitude_and_speed_for_a_purely_vertical_scenario` | covered |
| Provenance populated, `to_dict()` round-trips | `test_run_flight_populates_provenance`, `test_run_flight_result_to_dict_round_trips_through_json` | covered |

**Not a frozen-attitude model, θ follows velocity direction** (the ticket's "do not implement it
that way" warning): read `src/rocket_physics/dynamics/rhs_point.py` directly — the module
docstring states this explicitly and at length, and the equations (`dh/dt = V*sin(theta)`,
`dx/dt = V*cos(theta)*cos(psi)`) are structurally the gravity-turn form, not a fixed-θ
projectile. Confirmed by direct code read, not test inference alone.

**Verdict: M1's own acceptance list is fully covered, and the one trap the ticket calls out by
name (vertical-only test can't catch a missing `dθ/dt`) is specifically avoided** — the second
analytic case uses `θ₀=60°`, a genuinely inclined launch.

## 6. Documented limitations — honesty check

Compared each developer-flagged "known limitation" against the actual code:

- **`run_flight_from_scenario` hardcodes `drag=0`, reads thrust/mass-flow directly from `Motor`
  fields:** confirmed by reading `src/rocket_physics/simulations/flight.py` — `drag=lambda t, v:
  0.0` literally in the call to `run_flight`, and `_thrust_from_curve`/`LinearBurnMass` built
  directly from `scenario.motor.*`, bypassing `ModelRegistry` for those two families. The
  module's own docstring explains why (no `ModelSelection` field exists yet for `thrust`/`mass`
  in the config schema) — matches.
- **`rail_exit_speed` uses an arc-length-travelled proxy:** confirmed in
  `src/rocket_physics/metrics/flight.py` — trapezoidal integral of speed vs. time, compared
  against `rail_length`, falling back to the last sample if never reached. Docstring is explicit
  that this is a proxy, not a true rail-exit event, and names the exact reason (M1 has no
  rail-constrained phase). Matches.
- **`provenance.git_describe` hardcoded to `"unknown"`:** confirmed —
  `src/rocket_physics/simulations/flight.py` literally sets `git_describe="unknown"`, with a
  docstring comment explaining why shelling out to git from a pure L3 function would violate
  Seam 4. Matches.
- **M2/M3 not implemented, explicitly out of scope:** confirmed —
  `src/rocket_physics/dynamics/` contains only `frames.py`, `forces.py`, `rhs_point.py` (no
  `rhs_planar.py`/`rhs_6dof.py`); `docs/systems/flight.tex`'s M2/M3 subsections are `\restodo`
  stubs referencing the deferred tickets by number. Not filed as a gap, per the task's own
  instruction.

**All four documented limitations check out exactly as described — no misrepresentation found.**

## 7. Coverage gaps found

See §8 (defect list) for the two items filed. Everything else cross-checked against RP-001
through RP-008's acceptance text and §4/§5.4.1/§8 of the architecture doc is covered by an
existing, meaningful (non-tautological) test, as detailed in §3-§6 above.

## 8. Defect list

### DEF-1 (major, test-coverage gap — not a functional defect; behavior spot-checked and found correct)

**Title:** `simulations/flight.py::run_flight_from_scenario`'s Scenario→initial-state translation
logic has no dedicated unit test.

**Where:** `src/rocket_physics/simulations/flight.py`, function `run_flight_from_scenario`
(lines ~161-220). Module boundary is inside RP-008's own ticket scope.

**What's untested directly:** the function's own docstring (and this module's header docstring)
calls these out as RP-008's own non-trivial judgment calls, yet none has a test that asserts the
specific translation is correct:
- `theta0` derived from `scenario.site.rail_elevation` via `rail_elevation_to_flight_path_angle`
- `psi0` derived from `scenario.site.rail_azimuth` via `rail_azimuth_to_heading` (only for `d=3`)
- initial `mass0 = scenario.vehicle.dry_mass + scenario.motor.propellant_mass`
- `scenario.site.rail_length` → `rail_exit_speed` appearing in the result's `.metrics`
- the `d`/`n_members` keyword arguments actually changing `run_flight_from_scenario`'s behavior
- `motor.thrust_curve.kind == "named"` raising `ModelError` in `_thrust_from_curve`

**Current indirect coverage:** `tests/unit/test_api.py::
test_run_simulation_on_the_demo_rocket_fixture_returns_a_populated_result` calls
`api.run_simulation("flight", demo_rocket_fixture)`, which does exercise this function (the
fixture has `rail_elevation=85`, `rail_azimuth=90`, `rail_length=3.0`, non-zero `site.elevation`)
— but the test only asserts `apogee >= 0`, `provenance.seed == 42`, and that the result is
JSON-round-trippable. It does not assert `theta0`/`psi0`/`mass0` were derived correctly, and does
not assert `"rail_exit_speed" in result.metrics` even though the fixture sets a `rail_length`
that should produce it.

**Reproduction / verification performed:** I ran `run_flight_from_scenario` directly against the
demo fixture and inspected `result.trajectory.y[0, 0]` (the actual initial state vector) and
`result.metrics`:
```
rail_exit_speed in metrics: True
metrics: {'apogee': 100.00..., 'apogee_time': 0.05, 'rail_exit_speed': 14.04...}
initial state y0 (x,y,h,V,theta,psi,mass): [0, 0, 100, 0, 1.48352986, 1.57079633, 5.5]
```
`theta0 = 1.48352986 rad = 85.0°` (matches `rail_elevation`), `psi0 = 1.57079633 rad = 90.0°`
(matches `rail_azimuth`), `h0 = 100` (matches `site.elevation`), `mass0 = 5.5` (matches
`5.0 + 0.5`). I also directly called `_thrust_from_curve` with a `kind="named"` spec and
confirmed it raises `ModelError` with the documented message.

**Expected vs. actual:** expected direct, assertive unit tests for this logic given its own
docstring calls it out as judgment calls worth scrutiny; actual is zero direct tests, only
incidental non-assertive indirect coverage through one happy-path API test.

**Verdict:** the code I spot-checked is **correct** — this is a coverage gap, not a functional
bug. Filed as major (not minor) because this is exactly the kind of translation logic that
silently regresses when `config/` changes shape later, and the existing indirect test would keep
passing even if, say, `theta0`/`psi0` were swapped or `mass0` used only `dry_mass`.

**Suggested fix (for the developer, not performed by me):** add `tests/unit/simulations/
test_flight.py` cases (or a new `test_run_flight_from_scenario.py`) asserting the initial-state
vector and `rail_exit_speed` presence against a `Scenario` fixture, plus one asserting
`ModelError` on a `kind="named"` thrust curve.

### DEF-2 (minor, documentation)

**Title:** `README.md`'s "Usage" section is stale — claims `rocket_physics.api` "is not
implemented yet at this stage of the build", contradicting the actual, tested state.

**Where:** `README.md`, "## Usage" section:
> The public surface (`rocket_physics.api`) is not implemented yet at this stage of the build —
> see `dev/docs/task-stage1.md` ticket RP-008. Once it lands, a usage example will be added here.

**Actual state:** `rocket_physics.api` is fully implemented (`validate`, `run_simulation`,
`list_models`, `list_simulations`, `register_model`, `list_optimizations`) and covered by
`tests/unit/test_api.py` (12 tests, including a full end-to-end `run_simulation` → JSON
round-trip against the demo fixture). RP-008 is reported done and its acceptance criteria verify
clean in this report.

**Expected vs. actual:** README should either show the now-working usage example or at minimum
drop the "not implemented yet" claim; currently it misleads a reader checking out the repo fresh.

**Severity rationale:** minor — doesn't affect test suite, CI gates, or any acceptance criterion
in `task-stage1.md` (README freshness isn't itself a tracked acceptance item), but it's a real,
checkable discrepancy. Likely `readme-keeper`'s normal job (per `CLAUDE.md`'s "after
API/CLI/dependency/env/directory-structure changes") rather than a `developer` defect, flagging
for the orchestrator to route accordingly.

### Environment note (not a product defect — flagging for the project profile)

The ambient/global Python interpreter on this machine
(`C:\Users\KnaZ\AppData\Local\Programs\Python\Python312`, first on `PATH`) has `pytest 9.1.1`,
`ruff`, `mypy` installed but **not** `hypothesis` — running `python -m pytest -q` from a bare
shell in this worktree fails test collection
(`ModuleNotFoundError: No module named 'hypothesis'` in `tests/properties/test_integrator.py`).
The project's own `.venv` (via `uv`) has the correct dev dependency set, `hypothesis 6.170.23`
included, and an editable `rocket_physics` install. **Correct invocation:
`.venv/Scripts/python.exe -m pytest -q`** (or `uv run pytest`). CLAUDE.md's "Профиль проекта"
table still has this row as `TODO`; recording the exact command here so the next agent (and
`/adapt-kit`) doesn't re-discover this the hard way.

## 9. Summary

- **Test count verified personally:** 275 passed, 0 failed, 0 skipped — matches developer's
  reported number exactly, using the correct interpreter (`.venv`).
- **ruff check / ruff format --check / mypy:** all clean, verified personally.
- **Layering gate (`tests/test_layering.py`):** real, inspected in full — would catch a CLI
  import, a `__main__.py`, a console-scripts entry, an `fx27`/`cspace`/`euroc` token anywhere
  under `src/` or `tests/` (outside `tests/validation/`), a downward-import violation, a banned
  L0-L4 import, and a module-level purity violation. Confirmed via its own synthetic-fixture unit
  tests plus the real-tree scans, all currently green.
- **Docs↔code checker (`tests/test_model_docs.py`):** confirmed genuinely blocking (no marker,
  runs in the default `pytest` invocation, is one of the 275). Confirmed via its own unit tests
  that it has real detection logic for all three both-directions assertions; currently passes
  vacuously on two of three (no physics content written yet, by explicit ticket design) and
  non-vacuously on the third (8 model families match 8 `.tex` stubs).
- **M1 physics (RP-008/§5.4.1):** every acceptance-list bullet has a test that actually exercises
  the claimed behavior, including the one trap the ticket calls out by name (the inclined-θ₀
  analytic case genuinely exercises `dθ/dt`, not just the degenerate vertical case).
- **Documented limitations:** all four (hardcoded `drag=0`, direct `Motor` field reads instead of
  the registry, `rail_exit_speed` as an arc-length proxy, `git_describe="unknown"`) checked
  against the actual code and found accurately described, no misrepresentation.
- **Defects filed:** DEF-1 (major, test-coverage gap in `run_flight_from_scenario`'s
  Scenario-translation logic — code itself verified correct by manual spot-check, just
  undertested) and DEF-2 (minor, stale `README.md` "Usage" section). Zero functional defects
  found in the code itself.
