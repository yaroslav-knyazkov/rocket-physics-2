## Кратко (RU)

Независимая повторная проверка 6 тикетов (RP-NED-01..06) в worktree `stage3-ned`. Код проверен независимо от отчётов разработчика: пересчитаны вручную формулы ISA (сверено с ISO 2533:1975), интерполяция Wyoming sounding, hand-derived матрицы `R(q)`, знак гравитации NED — везде подтверждена корректность, расхождений с кодом не найдено.

**Итог:** 0 блокеров, 2 major, 4 minor. Major-находки — это устаревшие пометки `\notsim{...not coded...}` в `atmosphere.tex` (ISA и Wyoming-секции), которые теперь буквально неверны, потому что код появился именно в этой стадии; автоматический гейт (`check_model_docs.py`) это не видит, так как у этих абзацев нет `\label{eq:...}`. Minor — забытая ссылка на ENU во `frames.py`, устаревший `\restodo` про `R(q)` в `conventions.tex`, 2 ошибки `ruff check .` (E501) в `flight.py`, отсутствие прямых тестов для 5 новых констант ISA в `test_constants.py`. Полный прогон тестов (342) и докс-гейта (19) подтверждён независимо; `mypy` — ровно та самая известная ранее существовавшая ошибка в `barrowman.py`, новых нет.

**Рекомендация: GO** — можно сливать в `main`. Все найденные дефекты — документация/линт, не логика кода; ни один не влияет на корректность вычислений. Рекомендуется подчистить `\notsim`-пометки в `atmosphere.tex` и 2 строки `ruff` в `flight.py` до или сразу после слияния.

# QA Report — Stage 3 NED rewrite (independent re-verification)

Scope: 6 tickets (RP-NED-01..06) landed in worktree `stage3-ned`. This report is an independent re-check, not a repeat of developer's own verification.

## Baseline (independent re-run)

- `uv run pytest -q` (full suite): **342 passed** — confirmed independently, matches developer's claim.
- `uv run pytest tests/test_model_docs.py -q`: **19 passed** — confirmed independently.
- Ruff/mypy results: see end of report (project-wide section).

## Ticket RP-NED-02 — `R(q)` rotation utility (`dynamics/attitude.py`)

**Reindex correctness: PASS, verified independently.** `rotation_matrix` reindexes the project's scalar-first `(q0,q1,q2,q3)` to scipy's scalar-last `[x,y,z,w]` via `q_flat[:, [1, 2, 3, 0]]` — i.e. new order is `(q1,q2,q3,q0)`. That is the correct mapping (`x=q1, y=q2, z=q3, w=q0`). It happens exactly once, inside `rotation_matrix`; `rotate_rocket_to_ned` calls `rotation_matrix` rather than re-deriving it, so the "exactly one place" claim holds.

**Hand-derived test values independently recomputed — all correct, not merely self-consistent.** I derived the standard Hamilton scalar-first quaternion→DCM matrix from scratch (independent of scipy and of the test file):
```
R00=q0²+q1²-q2²-q3², R01=2(q1q2-q0q3), R02=2(q1q3+q0q2)
R10=2(q1q2+q0q3),    R11=q0²-q1²+q2²-q3², R12=2(q2q3-q0q1)
R20=2(q1q3-q0q2),    R21=2(q2q3+q0q1),    R22=q0²-q1²-q2²+q3²
```
and plugged in all 4 of the "hand-checked" test quaternions:
- `q=(c,s,0,0)` (90° about x, c=s=√2/2) → `[[1,0,0],[0,0,-1],[0,1,0]]` — matches test file exactly.
- `q=(c,0,s,0)` (90° about y) → `[[0,0,1],[0,1,0],[-1,0,0]]` — matches test file exactly.
- `q=(0,0,0,1)` (180° about z) → `[[-1,0,0],[0,-1,0],[0,0,1]]` — matches test file exactly.
- `q=(0.5,0.5,0.5,0.5)` (120° about (1,1,1)) → `[[0,0,1],[1,0,0],[0,1,0]]` — matches test file exactly.

All four check out against an independently-derived formula, not against scipy and not against the test author's own arithmetic. Combined with the fact the full suite (including these exact tests, which exercise the actual `rotation_matrix` implementation) passes, this closes the loop: the implementation's scipy-based output equals the independently-correct hand values, so the reindex is genuinely non-circularly verified, as the architecture spec demanded.

**Batch behavior: PASS, batch size 2 actually exercised.** `test_rotation_matrix_supports_a_batch_of_quaternions` and `test_rotate_rocket_to_ned_supports_a_batch_of_quaternions_and_vectors` both pass a `(2,4)`/`(2,3)` array and assert on `result.shape == (2, ...)` plus per-row values — genuine ensemble-axis coverage, not just a shape assertion with no value check.

No defects found in this ticket.

## Ticket RP-NED-01 — gravity direction ENU→NED sign flip

Files: `models/gravity/flat_earth_direction.py`, `tests/unit/models/test_gravity_flat_earth_direction.py`, `tests/unit/models/test_gravity_composite.py`, `dynamics/frames.py`.

**Sign correctness: PASS.** `gravity.tex` §model:gravity:direction (lines 65-72) defines the flat-Earth direction as `ê_gz`, "the downward ground-frame vertical" — purely a reference to whatever the ground frame's own convention makes "down" mean. `conventions.tex` (currently only partially filled in — the NED/rocket/rail transform triad itself is still a `\restodo`, see below) and the project's adopted NED convention (x=North, y=East, z=Down) mean "down" is the +z direction by definition. So `(0.0, 0.0, +1.0)` is the mathematically consistent flip — a flat-Earth "down" unit vector must have a positive z-component under z-down NED, same as it correctly had a negative z-component under the old z-up ENU. Confirmed: the new constant is right, not just differently wrong.

**No other stale-sign consumer found.** Grepped `src/` broadly for `(0,0,-1)`-shaped literals, "ENU", "z-up", "z_up" case-insensitively. `.direction()`'s return value is not numerically consumed anywhere in `src/` yet — `composite.py` just forwards it, `simulations/flight.py` only reads `.direction.name` (a registry selector string, not the vector) — matching the docstring's own claim ("M1 still only consumes magnitude"). So no second site silently keeps assuming the old `(0,0,-1)` convention.

**DEFECT (minor) — stale ENU reference left in `dynamics/frames.py`.** The ticket's own scope included a "frames.py docstring relabel," and the module's opening line *was* updated ("`dynamics/frames.py` -- L2: NED / body / rail frame definitions..."), but line 13 of the same docstring still reads:

> "Body-frame axes and a full rail-to-ENU rotation matrix are M2+ scope"

This is a leftover from the pre-rewrite ENU convention that the relabel pass missed. Low impact (comment-only, no behavior), but it actively contradicts the file's own new header one paragraph later and will mislead the next reader of this module about which ground-frame convention the eventual rail-to-ground rotation targets.

**DEFECT (minor) — `conventions.tex` §appendix:conventions still owes the NED transform triad and `R(q)` definition, unaffected by this rewrite.** Line 30-33 of `appendix/conventions.tex`: `\restodo{Still owed: the transforms between the rocket frame, the ground (NED) frame and the launch-rail frame; R(q) itself, used in eq:flight:m3 but not yet defined anywhere; ...}`. This predates the stage, but RP-NED-02 (below) just *defined* `R(q)` in code (`dynamics/attitude.py::rotation_matrix`) without closing this `\restodo` or adding an `Implements:`/`Docs:` citation pointing back at it. Not strictly in RP-NED-01's file list, but it is the direct documentation counterpart of "R(q) itself... not yet defined anywhere," and it is now false: R(q) **is** defined. Flagged here since it crosses both NED-01 (frame conventions) and NED-02 (R(q)). The automated docs<->code gate (`tools/check_model_docs.py`) does not catch this because the `\restodo` text is prose, not a `\notsim{}`/`\label{eq:...}` the checker parses — this is a silent doc/code drift the gate structurally cannot see.

## Ticket RP-NED-03/04 — ISA troposphere model (`models/atmosphere/isa.py`, `constants.py`, `protocols.py::AtmosphereState`)

**Constants: PASS, match ISO 2533:1975 / USSA-1976 exactly.** `T0=288.15 K`, `p0=101325 Pa` (`1.013250e5`), `R=287.05287 J/(kg·K)`, `L=-0.0065 K/m` (-6.5 K/km), `gamma=1.40` — all match the standard values given in the ticket brief and cross-checked against `appendix/constants.tex` line references cited in the comments.

**Formula: PASS, matches `atmosphere.tex` lines 52-58 exactly** (`T_a(h)=T0+Lh`; `p_a(h)=p0(T_a/T0)^(-g0/(LR))`; `rho=p_a/(R T_a)`; `a=sqrt(gamma R T_a)` from the "Speed of sound" subsubsection) — the code is a direct, unmodified transcription.

**Independent recomputation of sea-level and h=11000 m, done from scratch (not from the test file):**
- h=0: `T_a=288.15 K`, `p_a=101325 Pa` (exponent is 0 since T_a=T0), `rho = 101325/(287.05287*288.15) ≈ 1.225 kg/m³`, `a=sqrt(1.4*287.05287*288.15) ≈ 340.3 m/s` — matches the textbook ISA sea-level reference values (ρ₀=1.225 kg/m³, a₀=340.3 m/s) exactly.
- h=11000 m: `T_a=288.15-71.5=216.65 K` (matches the published ISA tropopause temperature exactly), exponent `=-g0/(L·R)=5.2559`, `p_a=101325*(216.65/288.15)^5.2559≈22632 Pa` (matches the published ISA 11km pressure, 22632 Pa), `rho=22632/(287.05287*216.65)≈0.3639 kg/m³` (matches the published ISA 11km density, 0.3639 kg/m³).

Both checkpoints reproduce published ISA reference-table values to the precision of manual arithmetic — strong independent confirmation the formula and constants are wired together correctly, not just internally self-consistent.

**DEFECT (major) — stale `\notsim{derived here, not coded}` on the ISA paragraph in `atmosphere.tex`.** Per `preamble.tex` (line 25): `\notsim` "states a *fact* about the simulator as it stands" — not a to-do marker (that is `\simtodo`'s job), a factual implementation-status claim the doc gate (`tools/check_model_docs.py`) explicitly trusts as ground truth when deciding whether an `Implements:` reference is required (assertion 2). `atmosphere.tex` line 45, the ISA paragraph's heading, still carries `\notsim{derived here, not coded.}` — now false: `models/atmosphere/isa.py::IsaTroposphere` is coded, tested, and used by `WyomingSoundingAtmosphere`'s own fallback path (RP-NED-05). This was not caught by the automated gate only because the ISA equation block itself carries no `\label{eq:...}` (confirmed in `isa.py`'s own docstring, which explains why it cites section/line numbers instead of an `Implements:` label) — so assertion 2 never fires on it either way. This is a real, user-visible claim in the paper that is now simply wrong, and it is invisible to CI. Same root cause as the `wyoming_sounding.py` finding below (RP-NED-05) — recommend the developer/documentation pass sweep `atmosphere.tex` for `\notsim` tags on paragraphs touched by this stage before landing, since the gate cannot do this for them.

**Coverage: no gaps found.** `IsaTroposphereConfig` (constructor) and `.state()` are both exercised; `speed_of_sound`/`ambient_temperature`/`ambient_pressure`/`density` are all asserted somewhere in the ISA test file (confirmed by reading the full test module — not reproduced here for brevity).

## Ticket RP-NED-05 — Wyoming sounding loader + model (`loaders/wyoming_sounding_csv.py`, `models/atmosphere/wyoming_sounding.py`)

**Unit conversions: PASS, all three correct.** hPa→Pa: `* 100.0` (correct: 1 hPa = 100 Pa). °C→K: `+ 273.15` (correct). g/kg→kg/kg: `/ 1000.0` (correct). Verified against the fixture's own first/last rows independently: 972.4 hPa → 97240.0 Pa ✓, 0.4 °C → 273.55 K ✓, 3.72 g/kg → 0.00372 kg/kg ✓ (all exactly reproduced by hand).

**Log-linear pressure interpolation: PASS, formula and arithmetic independently recomputed.** `p = exp(ln(p_lo) + t*(ln(p_hi)-ln(p_lo)))` with `t` the fractional height position — this is the correct log-linear-in-height form. I hand-recomputed the `h=550 m` interpolation test case (bracketed by the real `h=491`/`h=643` rows) completely independently of the test file and of the implementation: `t=59/152=0.3881579`, `T_a=272.8125 K` (exact — matches the test's `272.81249999999994` to float precision), `p_a≈96526 Pa` (matches the test's `96525.53964158606` within manual-arithmetic rounding), `rho≈1.2296` (matches `1.2298359682848186` within manual rounding), confirming the formula is correctly implemented, not just self-consistent with a possibly-wrong expected value.

**Clamp-below-minimum: PASS, genuinely clamps rather than extrapolating.** Traced the code path by hand: `h_in = np.maximum(h_in, self._height[0])` forces any query below the lowest sample up to exactly `height[0]`; the subsequent `searchsorted(..., side="right")` + `clip(1, len-1)` on that clamped value resolves to `idx_lo=0, idx_hi=1, t=0` — i.e. it runs the *same* interpolation code with `t=0`, which collapses to exactly the lowest sample's own `(p, T, w)`. This is not a separate "if below min: return lowest" branch that could silently diverge from the in-range path — it is the identical numeric path with a forced `t=0`, which is more robust against drift between a dedicated branch and the general case. `test_wyoming_sounding_clamps_to_its_lowest_sample_below_its_own_bottom` exercises exactly this and I traced it matches by hand.

**Fixture authenticity: plausible, but not independently verifiable from inside this review.** `tests/data/wyoming_sounding_sample.csv` has 146 real-looking rows: monotonically increasing height (491 m → 16078 m), ~20-second time spacing consistent with the "every 20th row of a 1 Hz original" claim in the loader's docstring, physically plausible temperature/pressure/mixing-ratio profile (temperature falls from +0.4°C to a tropopause-like minimum around -65°C near 11-12 km then the classic stratospheric near-isothermal/slight-rise pattern above that, not a smoothly-synthesized curve). I have no access to the original un-subsampled file to confirm it is a *verbatim* subsample rather than a hand-constructed lookalike, so I cannot fully confirm this specific claim — flagging as a residual trust gap rather than a defect, since nothing in the data itself looks synthetic or wrong.

**Seam-4 layering: PASS.** `models/atmosphere/wyoming_sounding.py` imports only `numpy`, `pydantic`, `rocket_physics.constants`, `rocket_physics.models.atmosphere.isa`, `rocket_physics.models.protocols` — no `pathlib`/`os`/`open`/`sys`/network import anywhere in the file. File I/O is confined to `loaders/wyoming_sounding_csv.py`, which correctly is the only one importing `pathlib`/using `open()`. Layering respected.

**DEFECT (major) — same stale `\notsim` problem as RP-NED-03/04, on the "Experimental data" paragraph.** `atmosphere.tex` line 73: `\paragraph{Experimental data.}` still carries `\notsim{neither coded nor derived -- no data source chosen yet, per the note below.}`, and line 83's `\restodo{Pick a station/archive for this report's launch site, and the fallback the model carries above the sounding's own top.}` is also now stale — RP-NED-05 picked exactly that: University of Wyoming sounding format, CSV loader, and an ISA-above-top / clamp-below-bottom fallback policy, all implemented and tested. Both the `\notsim` and the `\restodo` in this paragraph should have been resolved or rewritten as part of this ticket's documentation pass and were not. Same invisibility to the automated gate as the ISA case above (no `\label{eq:...}` on this paragraph's content either). This is the more consequential of the two `\notsim` staleness defects, since the paragraph also contains a `\restodo` that reads as an open question the ticket already closed — a future reader could easily re-litigate a decision ("pick a station/archive... and the fallback") that was already made and documented in the code's own docstrings.

**Coverage: no gaps found** across `WyomingSoundingAtmosphereConfig`, `WyomingSoundingAtmosphere.__init__`/`.state()`, and `load_wyoming_sounding_csv` — all exercised by the two test files, including the length-mismatch validator and all three altitude regimes (clamp/interpolate/ISA-fallback) plus a batch spanning all three.

## Ticket RP-NED-06 — aerodynamics docstring citation fixes

Checked the new line-number citations in `barrowman.py`, `linearized.py`, `tabulated.py` against the *current* `dev/docs/latex/models/aerodynamics.tex`, line by line:

- **`barrowman.py`** cites "lines 145-166" (both module and function docstring) for the Barrowman component-build-up paragraph. Verified: line 145 is exactly `\paragraph{Coefficients as analytical functions of body geometry}` and line 166 is exactly the paragraph's last line ("...it is replaced by a tabulated source"). **Correct**, and this is the fix the developer's own report called "the most extensive" — re-checked and it lines up exactly.
- **`linearized.py`** cites "lines 126-139" for the linearized-coefficient degenerate case, and separately "lines 28-34" for the force sign convention (`A_z = -q̄ S_ref C_Z`). Verified both: lines 126-139 run from "Evaluated at a fixed reference Mach..." through the hard-wired-RHS `\notsim`, which does contain the `C_Z = C_Z_alpha * alpha_z` formula the adapter implements; lines 28-34 are exactly the `\begin{equation}...A_z = -q̄ S_ref C_Z...\end{equation}` block. **Both correct.**
- **`tabulated.py`** cites "lines 168-177" for the CFD-coefficients paragraph. Verified: line 168 is `\paragraph{Coefficients from CFD}`, line 177 is the paragraph's last line ("...this report does not yet have"), matching the docstring's own paraphrase. **Correct.**

All three re-checked citations point at the right content. No defects found in this ticket's actual scope (citation correctness).

**Related but out-of-scope observation (pre-existing, not introduced by this ticket):** the same `\notsim{...not coded...}` staleness pattern flagged under RP-NED-03/04 and RP-NED-05 above also affects this file, but predates this worktree (barrowman.py/linearized.py were scaffolded in stage 2, before the NED rewrite): `aerodynamics.tex` line 117 (`\notsim{derived here, not coded.}`, Linearized coefficients heading) and line 147 (`\notsim{derived here in full, not coded; ...}`, Barrowman/geometric-coefficients heading) both still say "not coded" even though `linearized.py` and `barrowman.py` exist, are tested, and are correct. Unlike the atmosphere findings above, this is not something RP-NED-06 introduced or was asked to fix (its scope was citation line numbers only) — flagged here only because it is the same class of issue and a future documentation pass should sweep `aerodynamics.tex` too, not because it blocks this ticket.

## Ticket 6 — mass/thrust "no changes needed" claim

Independently read `models/mass/linear_burn.py` against `dev/docs/latex/models/mass.tex` and `models/thrust/constant.py` against `dev/docs/latex/models/thrust.tex` to verify the developer's claim of no drift.

**`mass/linear_burn.py`: PASS, confirmed no drift.** `linear_burn.py::LinearBurnMass.flow_rate(t)` returns `propellant_mass_kg/burn_time_s` for `0<=t<=burn_time_s`, else `0`. This is an exact transcription of `thrust.tex`'s "Constant flow rate" paragraph (line 70-77): `ṁ = m_prop,0 / t_b` for `0 <= t <= t_b`. The `Implements: eq:mass:prop` citation in the docstring resolves correctly to `thrust.tex:63` (`\label{eq:mass:prop}`, the propellant-depletion identity `dm_prop/dt = -ṁ`) — note this label legitimately lives in `thrust.tex`, not `mass.tex`, by design (`mass.tex` §model:mass:total explicitly defers "how it depletes" to `§model:thrust:depletion`; confirmed deliberate via `dev/docs/latex/rewrite-pending.md` lines 199-216, which documents the architect specifically fixing this exact citation during the latex rewrite). No regression, citation is live and correct.

**`thrust/constant.py`: PASS, confirmed no drift.** It is the generic constant-thrust test double (`thrust(t, ambient_pressure) -> thrust_n`, broadcasting over both args' shapes), carries no `Implements:` line by design (explicitly a test double, not a physics source per its own docstring), and nothing in `thrust.tex` was rewritten in a way that would require a change here — confirmed by reading the full `thrust.tex` file; the sections relevant to a constant-thrust model (none — `thrust.tex` has no "constant" paragraph of its own, since this adapter is a generic seam-conformance double, same role as `ConstantAtmosphere`) are unaffected.

No defects found in this ticket. The developer's "verified, no changes needed" claim holds up under independent re-derivation.

## Project-wide checks

**Full suite:** `uv run pytest -q` → **342 passed**, confirmed independently (matches expected count).

**Docs gate:** `uv run pytest tests/test_model_docs.py -q` → **19 passed**, confirmed independently.

**`uv run ruff format --check .`** → clean, 134 files already formatted. No issues.

**DEFECT (minor) — `uv run ruff check .` is NOT clean on the full tree: 2 `E501` (line-too-long) errors in `src/rocket_physics/simulations/flight.py`, lines 31 and 35** (105 and 103 chars respectively, both inside the module's own docstring, in prose mentioning the RP-016 aerodynamics adapters and the gravity-direction registry lookup). This contradicts the stated gate ("ruff check . green after each commit"). I could not determine from file content alone (git history inspection is out of scope for this review — no git commands permitted) whether this predates the worktree or was introduced by a docstring edit during this stage; `flight.py` is touched by this stage only insofar as it reads `scenario.environment.gravity.direction.name` (RP-NED-01-adjacent, confirmed earlier in this report), and the two offending lines sit in the same docstring block, a few lines above that gravity-direction bullet, which raises the possibility they were nearby edits. Regardless of origin, this is a currently-failing state of a gate the project profile marks as required before QA (`CLAUDE.md` "Профиль проекта": `ruff check .` listed as a blocking lint gate) — recommend the developer run `uv run ruff check .` (not scoped to touched files) before landing and either wrap the two long lines or confirm/record that they predate this stage.

**mypy:** `uv run mypy` → **1 error**, exactly where expected: `src/rocket_physics/models/aerodynamics/barrowman.py:90`, `Unsupported operand types for / ("float" and "None")` on `s / d_ref` (`d_ref` is `float | None` from `geometry.get("reference_diameter")`). Matches the task brief's description of "the one pre-existing unrelated barrowman.py arithmetic error" exactly — confirmed no new mypy issues anywhere else in `src/`.

**Coverage gap — DEFECT (minor): the 5 new `ISA_*` constants in `constants.py` have no direct unit test in `tests/unit/test_constants.py`.** That file's own module docstring states the project convention explicitly: each constant gets a literal-value assertion there, "what makes `tests/unit/test_constants.py` a real check rather than a tautology" — and `constants.py`'s own module docstring repeats the same framing. In practice, only `STANDARD_GRAVITY_M_S2` has such a test; `ISA_SEA_LEVEL_TEMPERATURE_K`, `ISA_SEA_LEVEL_PRESSURE_PA`, `ISA_DRY_AIR_GAS_CONSTANT_J_KG_K`, `ISA_TROPOSPHERE_LAPSE_RATE_K_M` and `ISA_SPECIFIC_HEAT_RATIO` have none. They are *indirectly* exercised — `test_atmosphere_isa.py`'s hand-computed reference-value tests would fail if any of these literals were wrong — so this is not a silent correctness gap, but it is a direct violation of the project's own stated self-testing convention for this file, and the indirect coverage is less legible to a future reader checking "is this constant's value itself verified" the way `test_constants.py` is supposed to answer.

**Other coverage check:** every other public class/function introduced or touched by the six tickets (`FlatEarthDirection.direction`, `rotation_matrix`, `rotate_rocket_to_ned`, `IsaTroposphere.state`, `WyomingSoundingAtmosphere.state`, `WyomingSoundingAtmosphereConfig`'s validator, `load_wyoming_sounding_csv`) has at least one, usually several, direct tests. No other gaps found.

## Summary and verdict

**Defect tally:**
- Blocker: 0
- Major: 2 — stale `\notsim{...not coded...}` in `atmosphere.tex` for the ISA paragraph (RP-NED-03/04) and the Experimental-data/Wyoming paragraph (RP-NED-05), both now factually false and both invisible to the automated docs<->code gate because neither paragraph carries an `eq:*` label.
- Minor: 4 — stale ENU reference in `dynamics/frames.py` line 13 (RP-NED-01); stale `R(q)`-undefined `\restodo` in `conventions.tex` (RP-NED-01/02 boundary); 2 `ruff check .` E501 errors in `flight.py` (project-wide); missing direct `test_constants.py` coverage for the 5 new `ISA_*` constants (project-wide, RP-NED-03/04).

**All core correctness claims independently re-verified, with no code-level defects found:**
- Gravity NED sign flip is mathematically consistent, no other stale-sign consumer in `src/`.
- `R(q)`'s scalar-first/scalar-last reindex is correct, happens exactly once, and all 4 "hand-checked" test values were independently re-derived from the standard Hamilton quaternion→DCM formula and matched exactly; batch behavior genuinely exercised at size 2.
- ISA formulas and constants reproduce published ISO 2533:1975 reference values (sea level and 11 km) to manual-arithmetic precision.
- Wyoming sounding unit conversions, log-linear pressure interpolation, and the below-minimum clamp were all traced/recomputed by hand and are correct; Seam-4 layering (no file I/O in the model, only in the loader) is respected.
- All three re-checked aerodynamics docstring line-citations (`barrowman.py`, `linearized.py`, `tabulated.py`) point at the correct `aerodynamics.tex` content.
- Mass/thrust "no changes needed" claim confirmed independently — no drift.
- Full suite (342) and docs gate (19) pass independently; `mypy` shows exactly the one expected pre-existing `barrowman.py` issue and nothing new.

**Recommendation: GO.** Nothing found here blocks landing into `main` — every defect is a documentation/lint gap, not a code-correctness issue, and the major findings (stale `\notsim` tags) are latent problems the automated gate structurally cannot catch, not regressions caused by weak testing. Suggest a quick follow-up (can be pre- or post-merge, developer's call): fix the 2 `ruff` E501 lines, add direct literal-value tests for the 5 `ISA_*` constants, and sweep `atmosphere.tex`'s `\notsim` tags for the ISA/Experimental-data paragraphs (and ideally the `frames.py`/`conventions.tex` ENU/`R(q)` leftovers) in the next documentation pass.


