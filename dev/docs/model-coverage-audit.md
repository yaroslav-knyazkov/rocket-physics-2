# Model coverage audit — LaTeX vs code (Stage 3 post-NED-landing)

## Кратко (RU)

- Аудит сопоставляет 8 латех-файлов моделей (`gravity`, `mass`, `thrust`, `aerodynamics`,
  `atmosphere`, `wind`, `sensors`, `actuation`) с реальным кодом в `src/rocket_physics/models/*`,
  `dynamics/*`, `registry.py`, `simulations/flight.py`.
- По семействам (вариант = подмодель из латеха): gravity 2/6 закодировано и зарегистрировано;
  mass 2/3 метода истощения массы закодированы (0 зарегистрировано — по архитектуре, не баг),
  центр масс и инерция (скаляр/тензор) не закодированы; thrust 5/9 закодировано (1
  зарегистрировано, тяга читается напрямую из `Motor`); aerodynamics 5/7 закодировано (2
  зарегистрировано: linearized + tabulated, Barrowman — осознанно не адаптер, а хелпер);
  atmosphere 5/7 закодировано (1 зарегистрировано — только `constant`; ISA и Wyoming-зондирование
  закодированы и протестированы, но НЕ зарегистрированы — осознанное решение, не ошибка).
- Ветер (wind): ситуация решённая, без незакрытых хвостов. `wind.tex` — пустая заглушка, реальный
  текст переехал в `atmosphere.tex` как подраздел (решение пользователя 2026-12-02); в коде
  `family="wind"` в реестре остаётся отдельным семейством — это осознанное удобство реализации,
  не противоречие. Все три источника (`wind.tex`, `atmosphere.tex`, `model-inventory.tex`)
  согласованы между собой.
- Sensors/actuation: обе — зарезервированные имена, в коде только `__init__.py` с докстрокой,
  называющей будущие файлы; 0 зарегистрированных адаптеров у обеих. Текст `model-inventory.tex`
  про них точен. Решение — удалить папки или начать их наполнять — оставлено оркестратору/
  пользователю, здесь не принимается.
- Важная находка: несколько `\notsim` в `aerodynamics.tex` и `atmosphere.tex` **устарели** —
  утверждают "не закодировано", хотя код уже есть и даже подключён к расчёту (linearized aero,
  Barrowman, скорость звука, термо-соотношения с влажностью). Один случай — обратный: в `mass.tex`
  раздел про центр масс не закодирован, но не имеет `\notsim` вовсе (единственный немаркированный
  пробел в аудите). Подробности и построчные ссылки — в §9 документа.

## Table of contents

- [Scope and method](#scope-and-method)
- [Registry summary](#registry-summary)
- [1. Gravity](#1-gravity)
- [2. Mass](#2-mass)
- [3. Thrust](#3-thrust)
- [4. Aerodynamics](#4-aerodynamics)
- [5. Atmosphere (incl. Wind)](#5-atmosphere-incl-wind)
- [6. Wind — settled or loose end?](#6-wind--settled-or-loose-end)
- [7. Sensors](#7-sensors)
- [8. Actuation](#8-actuation)
- [9. Stale-marker findings (notsim/restodo text that no longer matches code)](#9-stale-marker-findings)
- [10. Summary table](#10-summary-table)

## Scope and method

Cross-referenced `dev/docs/latex/models/{gravity,mass,thrust,aerodynamics,atmosphere,wind,sensors,
actuation}.tex` and `dev/docs/latex/appendix/model-inventory.tex` against
`src/rocket_physics/models/*`, `src/rocket_physics/dynamics/*`, `src/rocket_physics/models/
registry.py`, `src/rocket_physics/simulations/flight.py`, `src/rocket_physics/simulations/
registry.py`. `\notsim{}`/`\restodo{}`/`\simtodo{}` markers were grepped as a starting signal, then
every claim was checked against the actual adapter files, the registry, and `flight.py`'s wiring
— several markers were found stale (see §9) and are reported as such rather than trusted.

Gating codes used per variant:
- **(a) M1/D7-gated** — needs 2D/3D dynamics or an attitude state the point-mass sim does not
  carry (deferred standing decision D7, reaffirmed 2026-12-04).
- **(b) blocked on something else concrete** — missing data/source decision, no altitude
  representation at the call site, etc. — not a scope decision, a concrete prerequisite.
- **(c) simply not done, no blocker** — an actual gap worth flagging to the user.

## Registry summary

`src/rocket_physics/models/registry.py::register_builtin_adapters` registers exactly 7 entries
across 5 families:

| Family | Registered entries | Count |
|---|---|---|
| `atmosphere` | `constant` | 1 |
| `wind` | `zero` | 1 |
| `thrust` | `constant` | 1 |
| `gravity_magnitude` | `constant` | 1 |
| `gravity_direction` | `flat-earth` | 1 |
| `aerodynamics` | `linearized`, `tabulated` | 2 |
| `mass` | — | **0** |
| `sensors` | — | **0** |
| `actuation` | — | **0** |

`mass` has **zero registered adapters** despite two real coded adapters existing on disk
(`models/mass/linear_burn.py`, `models/mass/from_curve.py`) — by design, per both files' own
docstrings: `Motor`/`Scenario` has no `ModelSelection` field for the mass family, so
`simulations/flight.py` builds `LinearBurnMass` directly from `Motor.propellant_mass`/
`burn_time` rather than going through the registry (same pattern as `thrust`, which *is*
registered but whose registered `constant` entry is likewise not what `flight.py` actually uses
for a `Scenario` run — `flight.py` reads `Motor.thrust_curve` directly instead, document in its
own module docstring). `thrust` has only `constant` registered even though `curve.py` and
`pressure_corrected.py` exist as tested, working adapters — not registered because nothing wires
them into `flight.py` yet (see §3).

`sensors`/`actuation` are confirmed-empty placeholder packages (see §7/§8) — not a bug, matches
both their own `.tex` sections and `model-inventory.tex`'s framing exactly.

## 1. Gravity

`gravity.tex` derives 2 magnitude variants + 4 direction/field variants (one magnitude/direction
pair is split per §17/D2). **2 of 6 coded and registered**, the only pair that is mutually
consistent (Flat-Earth direction pairs with Constant magnitude by construction).

| Variant | What it is | Status |
|---|---|---|
| Magnitude: Constant (`gravity.tex:18`) | `‖g‖ = g0` everywhere | **CODED + REGISTERED** — `models/gravity/constant.py::ConstantGravityMagnitude`, registry `gravity_magnitude.constant` |
| Magnitude: Radial/inverse-square (`:28`) | `g(r) = mu_E/r^2`, spherical Earth | NOT CODED — (c) no blocker stated beyond not yet done; tex's own `\notsim` ("derived here, not coded") is accurate and current |
| Magnitude: Oblateness/J2 (`:44`) | leading zonal-harmonic correction to the above | NOT CODED — (c)/depends on Radial landing first (tex: "behind the radial entry it refines") |
| Direction: Flat-Earth (`:65`) | fixed downward ground-vertical | **CODED + REGISTERED** — `models/gravity/flat_earth_direction.py::FlatEarthDirection`, registry `gravity_direction.flat-earth` |
| Direction: Radial (`:74`) | points at Earth's centre | NOT CODED — (b) blocked: "not usable alone: it pairs with the radial magnitude, also not coded" |
| Direction: Ellipsoidal/geodetic (`:86`) | WGS84 ellipsoid-normal direction | NOT CODED — (c), the direction-side counterpart of J2, same no-blocker status |
| Numerical field (EGM2008/EGM96) (`:113`) | gridded gravity field by interpolation | NOT CODED — **declined by design**, not deferred: tex explicitly says "no adapter is expected" pending an orbital extension this project does not plan |

`models/gravity/composite.py::CompositeGravity` is a pure composition helper (not itself a
registry entry, by design — §17 rationale) that `flight.py` uses to combine the two registered
adapters into one `.magnitude`/`.direction` object. None of the 5 uncoded variants are M1/D7-gated
in the attitude sense — they are gated on their own research/data decisions (radial pairing,
J2 derivation, geodetic transform, EGM data source), independent of 2D/3D dynamics. The `\notsim`
markers in `gravity.tex` all read as accurate against current code.

## 2. Mass

`mass.tex` has 4 distinguishable deliverables: total mass over time (with 3 depletion sub-methods
cross-referenced from `thrust.tex`), centre-of-mass travel, scalar inertia `I_yy(t)`, and tensor
inertia `I(t)`.

| Variant | What it is | Status |
|---|---|---|
| Total mass, constant-flow depletion (`:7`, method in `thrust.tex:74`) | linear burn, `m(t)` falls at one constant rate | **CODED, wired into every run** — `models/mass/linear_burn.py::LinearBurnMass`, built directly from `Motor.propellant_mass`/`burn_time` in `flight.py` (not via registry — see registry summary) |
| Total mass, thrust-curve-coupled depletion (`thrust.tex:94`) | `mdot(t) = T(t)/(g0 Isp)`, follows the measured curve | **CODED, not wired** — `models/mass/from_curve.py::FromCurveMass`, tested directly; (c) no run constructs it — a real gap the `thrust.tex:54` `\notsim` already flags accurately |
| Total mass, "plain data" (`thrust.tex:127`) | a measured/simulated `m(t)` history read directly, no flow-rate model | NOT CODED — (c)/(b) borderline: no data-loading decision made for this tier; tex gives it no `\notsim` of its own (undermarked rather than wrong) |
| Centre of mass over time, `x_m(t)` (`:27`-`:52`) | two-part lump (inert + propellant) weighted station | NOT CODED — **(c), no blocker, and the tex gives this subsubsection no `\notsim` marker at all** (the only unmarked-but-uncoded item found in this family — see §9) |
| Moment of inertia, scalar `I_yy(t)` (`:58`-`:81`) | parallel-axis two-part reduction, pitch-plane | NOT CODED — (a) M1/D7-gated: tex's own `\notsim` ("not coded, and with no consumer: no run integrates a moment equation") is accurate — needs M2 (pitch-plane rotational EOM) |
| Moment of inertia, tensor `I(t)` (`:85`-`:107`) | same reduction in vector form, 3-axis | NOT CODED — (a) M1/D7-gated, same reasoning, needs M3 |

Grain inertia `I_prop(t)` that both inertia variants depend on lives in `thrust.tex` §model:
thrust:grain (see §3) and is also not coded, for the same (a) reason.

No `mass` family has any registry entry (§ Registry summary) — both real adapters are wired
directly by `flight.py` from `Motor` fields, by design, not oversight.

## 3. Thrust

`thrust.tex` distinguishes: thrust magnitude (curve-read + ambient-pressure correction), 3
depletion methods (cross-referenced above under Mass), grain inertia, thrust direction, thrust
vector noise, and multi-motor summation.

| Variant | What it is | Status |
|---|---|---|
| Magnitude: interpolated static curve (`:22`-`:35`) | `T(t)` read from a motor data sheet | **CODED, wired into every run** — `models/thrust/curve.py::ThrustCurve` exists, but `flight.py` actually reads `Motor.thrust_curve` directly via its own `_thrust_from_curve` helper (same no-`ModelSelection`-field reasoning as mass); registry has `thrust.constant` only, for standalone/analytic-test use |
| Magnitude: ambient-pressure correction (`:37`-`:49`) | `T(p_a) = T_meas(p_a0) + A_e(p_a0 - p_a)` | **CODED, not wired** — `models/thrust/pressure_corrected.py::PressureCorrectedThrust`, tested directly; (c) no run constructs/wraps it with `ThrustCurve` — tex's own `\notsim` is accurate |
| Depletion: constant flow rate (`:74`) | see Mass §2 | **CODED, wired** (`LinearBurnMass`) |
| Depletion: thrust-curve coupled (`:94`) | see Mass §2 | **CODED, not wired** (`FromCurveMass` + `ThrustCurve`) |
| Depletion: plain data (`:127`) | see Mass §2 | NOT CODED |
| Grain inertia `I_prop(t)` (`:130`-`:169`) | core/end/whole-surface burner geometry -> inertia | NOT CODED — (a) M1/D7-gated, tex's own `\notsim` ("no run has an inertia to assemble this into") accurate |
| Thrust direction (`:171`-`:186`) | fixed/misaligned vs gimballed through actuation | NOT CODED — (a) M1/D7-gated: "the one dynamics model ... carries no attitude for a gimbal angle to act on" |
| Thrust vector noise (`:188`-`:218`) | time-varying off-axis transverse force | NOT CODED — (a) M1/D7-gated, same reasoning as direction |
| Multi-motor summation (`:220`-`:238`) | sum of per-motor thrust vectors + moments | NOT CODED — (a) M1/D7-gated; tex's own `\simtodo` correctly scopes what a future clustered/staged vehicle would need |

All of this family's `\notsim`/`\simtodo` markers checked out as accurate and current — this is
the best-maintained family in the report (it already states file paths and the exact
wired/not-wired distinction, and matches code exactly).

## 4. Aerodynamics

`aerodynamics.tex` opens with a section-wide `\notsim` claiming "nothing in this section is
coded ... the point-mass right-hand side zeroes the drag term" (`:4`). **This top-level claim is
stale** (see §9) — drag is now real in M1. Per-variant:

| Variant | What it is | Status |
|---|---|---|
| Force magnitude / dynamic pressure / reference length (`:9`-`:98`) | force assembly machinery, consumed by every coefficient source below | **CODED** — `dynamics/forces.py::drag_force` (axial only, M1 is zero-lift by construction), fed by `simulations/flight.py::_aero_drag_from_models` |
| Linearized coefficients (`:115`-`:140`) | first-order Jacobian about reference Mach, `C_X0` + `C_Z_alpha * alpha` | **CODED + REGISTERED, wired into every run** — `models/aerodynamics/linearized.py::LinearizedAero`, registry `aerodynamics.linearized`; tex's own `\notsim` ("derived here, not coded") is **stale** |
| Coefficients from body geometry / Barrowman (`:142`-`:163`) | nose + fin component build-up -> `C_Z_alpha`, `x_cp` | **CODED as a pure helper, deliberately not a registered adapter** — `models/aerodynamics/barrowman.py::barrowman_coefficients` (§22 D3, user-approved: feeds `LinearizedAeroConfig`, not an `AeroModel` of its own); tex's `\notsim` ("derived here in full, not coded") is **stale** |
| Coefficients from CFD/tabulated (`:165`-`:174`) | table over Mach (+ incidence), interpolated | **CODED + REGISTERED as a provisional minimal scaffold** — `models/aerodynamics/tabulated.py::TabulatedAero` (Mach-only `np.interp`, `alpha_z` ignored — "not the general N-dimensional interpolator the full model will eventually need"), registry `aerodynamics.tabulated`; tex's `\notsim` ("neither coded nor derived, blocked on data") is **stale on the "coded" half** — the scaffold exists, real CFD/wind-tunnel *data* to fill it is still the genuine (b) blocker |
| Aerodynamic angles (`:176`-`:220`) | `alpha_z`/`alpha_y` resolution via body rotation | **PARTIALLY CODED** — M1 hardcodes `angle_of_attack=0.0` (exact for zero-AoA point mass, `flight.py` comment), the general `R^T(v - v_wind)` resolution needing attitude is (a) M1/D7-gated |
| Damping coefficients `C_mq`, `C_lp` (`:222`-`:253`) | rate-dependent moment terms | NOT CODED — (a) M1/D7-gated, tex's own `\notsim` ("no place to enter until a moment equation runs") is accurate |

Net: of the two *source* tiers that matter for M1 (linearized, tabulated/CFD-scaffold), both are
coded and registered; Barrowman is coded as the correct non-adapter helper feeding linearized.
Everything genuinely gated on a moment equation (damping) or on real CFD/tunnel data (full
tabulated model) is correctly absent. The family's `\notsim` markers are the most out-of-date of
any file in this audit — three of five read as though RP-016/the aero-wiring tickets never
happened.

## 5. Atmosphere (incl. Wind)

`atmosphere.tex` has 4 data-source tiers, a thermo/humidity derivation, speed of sound, viscosity,
and (as a subsubsection) wind's own 4 tiers — see §6 for why wind lives here rather than as a
sixth family.

| Variant | What it is | Status |
|---|---|---|
| Constant (`:29`) | fixed `rho0`/`p0`/`T0` everywhere | **CODED + REGISTERED, the only atmosphere tier any run reads today** — `models/atmosphere/constant.py::ConstantAtmosphere`, registry `atmosphere.constant` |
| ISA / troposphere (`:41`-`:70`) | piecewise-linear temperature -> pressure/density by hydrostatic+ideal-gas | **CODED, not registered** — `models/atmosphere/isa.py::IsaTroposphere` (troposphere-only layer, by design per its own docstring), tested directly; (c) no run can select it — tex's own `\notsim` is accurate |
| Experimental / Wyoming sounding (`:72`-`:92`) | measured balloon sounding, log-p interpolation, ISA fallback above top, clamp below bottom | **CODED, not registered** — `models/atmosphere/wyoming_sounding.py::WyomingSoundingAtmosphere` + `loaders/wyoming_sounding_csv.py`, tested directly; (c) no run can select it — tex's own `\notsim` is accurate |
| Projected/forecast (`:94`-`:105`) | GFS/HRRR-style forecast profile | NOT CODED — (b) blocked: "no forecast product chosen yet", tex's own `\restodo` is the open question |
| Thermo relations (hydrostatic+ideal-gas, humidity/virtual-temp) (`:107`-`:164`) | derives `p_a`/`rho` from a temperature profile; humidity via virtual temperature | **CODED** inside both ISA and Wyoming adapters (`T_v = T_a(1+0.608w)`, `rho = p_a/(R T_v)`) — tex's own `\notsim`/`\restodo` here are **stale** (see §9): the "which of the two forms, mixing ratio vs other humidity input" question tex still poses as open is already answered in code (virtual-temperature form, mixing-ratio input) |
| Speed of sound (`:166`-`:184`) | `a = sqrt(gamma R T_a)`, feeds Mach | **CODED** in both ISA and Wyoming (`speed_of_sound` field of `AtmosphereState`), and consumed by `flight.py::_aero_drag_from_models` for `mach`/`FlowState` — tex's own `\notsim` ("no coefficient model ... takes a Mach number, there being no aerodynamics in it at all") is **stale** (see §9) |
| Viscosity / Sutherland's law (`:186`-`:214`) | `mu(T_a)`, feeds Reynolds number | NOT CODED — (c)/reserved, tex itself frames this as "a reserved name and formula with no consumer anywhere else in this document", open `\restodo` whether it's ever needed; accurate as-is |

Wind tiers (subsection of this file, `:220`-`:309`):

| Variant | What it is | Status |
|---|---|---|
| Constant, zero case (`:229`-`:238`) | `v_wind = 0` | **CODED + REGISTERED, the only wind tier any run reads** — `models/wind/zero.py::ZeroWind`, registry `wind.zero` |
| Constant, nonzero case (`:229`-`:238`) | `v_wind = v_wind0 != 0` | NOT CODED — (a) M1/D7-gated: "the point-mass model has no incidence for a wind to disturb" — accurate, and also (c)-adjacent since nothing stops a trivial nonzero-constant adapter existing unused the way `ConstantAtmosphere` does, it's simply not been written |
| Analytical / power-law boundary-layer (`:240`-`:284`) | Davenport/Hellmann exponent profile with height | NOT CODED — (b) blocked: terrain-class table + altitude cutoff not yet picked, tex's own `\restodo` |
| Real data / measured sounding (`:286`-`:296`) | component-based (u,v) interpolation vs height | NOT CODED — (b) blocked: no data source chosen, tex's own `\restodo` |
| Vector field / mesoscale NWP (`:298`-`:309`) | full 3D+time field, e.g. WRF-ARW | NOT CODED — (b)/(c) borderline: tex itself says "not yet established as worth [doing]" pending a decision on whether a sounding-rocket trajectory even needs a full field over one profile |

One atmosphere adapter exists for M1 as the only one that is *exact* given the current wiring:
`flight.py::_aero_drag_from_models` evaluates density/speed-of-sound at a single fixed
`reference_altitude` (not the vehicle's live altitude), which is lossless for `ConstantAtmosphere`
but would become a real approximation — needing a genuine `rhs_point.py` signature change to pass
altitude through — the day ISA or Wyoming is registered for the `atmosphere` family. This is
flagged explicitly in `flight.py`'s own docstring and is accurate; it is the concrete (b) blocker
that explains why registering ISA/Wyoming is not just a one-line registry addition.

## 6. Wind — settled or loose end?

**Settled, no loose end.** Three independent sources all agree and cross-reference each other
consistently:

- **`dev/docs/latex/models/wind.tex`** is deliberately empty of rendered content and deliberately
  NOT `\input` by `main.tex` — a comment block explains exactly why: the wind derivation and its
  `\label{model:wind}` moved into `atmosphere.tex` as a subsubsection (user decision 2026-12-02:
  "wind is a property of the air the vehicle flies through, not a model family a reader looks up
  on its own"), and the stub file is kept on disk *only* because
  `tools/check_model_docs.py`'s `model_family_docs_in_tex` assertion globs `models/*.tex` and
  requires a 1:1 match against `src/rocket_physics/models/*/` package directories — deleting the
  stub would break that check since `models/wind/` is a real code package.
- **`dev/docs/latex/models/atmosphere.tex:216`-`:227`** carries the actual content, with its own
  explanatory comment restating the same 2026-12-02 decision and noting `\label{model:wind}`
  moved with the content verbatim so existing `\S\ref{model:wind}` cross-refs elsewhere
  (`systems/flight.tex`, `models/aerodynamics.tex`) still resolve.
- **`dev/docs/latex/appendix/model-inventory.tex`** (already rewritten this stage) states the
  same thing a third way, explicitly distinguishing the documentation-level decision from the
  code-level convenience: "wind is not a sixth family but a subsection of atmosphere ... even
  though it keeps its own adapter family in the code registry (`family="wind"`,
  `models/registry.py`) as an implementation convenience only."

Code matches all three: `src/rocket_physics/models/wind/zero.py::ZeroWind` is registered as
`family="wind", name="zero"` in `models/registry.py` — a real, intentional code-level family that
does not imply a real physical-model-family status in the report's own reader-facing structure.
No contradiction anywhere in this chain; nothing to resolve.

## 7. Sensors

`dev/docs/latex/models/sensors.tex` (690 bytes) says, verbatim in substance: nothing in this
family is coded, there is no sensor model of any kind, and a run has no controller to read one — a
sensor selection is accepted in configuration and then ignored. Its `\restodo` asks for two future
models: an ideal sensor (reports true state) and a noisy sensor (bias + scale-factor error +
seeded zero-mean noise), explicitly scoped to matter only once a controller exists.

Code matches exactly: `src/rocket_physics/models/sensors/__init__.py` contains only a one-line
docstring, `"""L1 sensor models: ideal.py, noisy.py."""` — naming the two files the `\restodo`
describes, with **no actual module files present** and **zero registered adapters** (confirmed by
grep of `models/registry.py` for `"sensor"` — zero hits). `Control.sensor` is validated
shape-only in `config/` and never looked up or used by `flight.py` (its own docstring says so
explicitly: "`Environment.wind` and `Control.sensor` are validated (shape-only) but never looked
up or used").

`model-inventory.tex`'s current text ("Actuation and sensors are reserved names for later work,
not active families today: neither has a single registered adapter ... only the empty
placeholder packages") is **accurate**, verified independently against the registry and the
package contents, not just restated from the inventory file itself.

This factual picture — reserved name, zero adapters, empty placeholder package whose own
docstring names the two files a future ticket would add — is current and consistent across the
`.tex` section, the inventory appendix, and the code. No gap between what the docs claim and what
exists. Whether to now write real content, leave the placeholder as-is, or remove the folder is a
product decision for the orchestrator to put to the user — not resolved here.

## 8. Actuation

`dev/docs/latex/models/actuation.tex` (775 bytes) says, verbatim in substance: nothing in this
family is coded, and nothing is actuated in the zero-lift point-mass model that is the simulator's
only dynamics model — there is no command for an actuator to attain. Its `\restodo` asks for two
future models: an ideal actuator (attains a commanded deflection instantaneously) and a
first-order lag (approaches it with a time constant + rate limit), explicitly held "for the
airbrake and gimbal problems that arrive with the rigid-body models" — i.e. tied to the same D7
deferral as the rest of the attitude-dependent physics.

Code matches exactly: `src/rocket_physics/models/actuation/__init__.py` contains only
`"""L1 actuation models: airbrake.py, first_order_lag.py, ideal.py."""` — again naming future
files that do not exist yet, **zero module files present**, **zero registered adapters**
(grep of `models/registry.py` for `"actuation"` — zero hits). `thrust.tex:181`'s own reference to
"the actuator that attains a commanded delta is reserved, with no content yet
(\S\ref{model:actuation})" is consistent with this.

Same conclusion as sensors: `model-inventory.tex`'s framing is accurate and verified
independently; this is a clean, consistent "reserved name" state with no documentation/code
mismatch, and the delete-vs-keep-vs-write-content call belongs to the orchestrator/user, not
decided here.

## 9. Stale-marker findings

Per the task brief's warning that markers "have gone stale multiple times this project," every
`\notsim`/`\restodo` claim was checked against actual code rather than trusted. Findings, worst
first:

1. **`aerodynamics.tex:4`** (section-wide `\notsim`): "nothing in this section is coded — the
   point-mass right-hand side zeroes the drag term ... read by no run." **Stale.** Drag is real
   in M1 since the aero-wiring tickets (`simulations/flight.py::_aero_drag_from_models`,
   `dynamics/rhs_point.py`'s `net_axial_force(thrust, drag)`). Git log confirms the wiring
   commit (`0c8263e`, "aerodynamics zero-drag wiring into M1 RHS") post-dates the adapter
   creation commit (`2a6a165`), and a later cleanup pass (`RP-NED-06`, "fix stale latex citations
   in aerodynamics adapters") touched code docstrings but this top-level `.tex` claim was missed.
2. **`aerodynamics.tex:117`** (Linearized coefficients `\notsim`: "derived here, not coded").
   **Stale.** `models/aerodynamics/linearized.py::LinearizedAero` is coded, registered
   (`aerodynamics.linearized`), and is the adapter every default M1 run actually exercises.
3. **`aerodynamics.tex:144`** (Barrowman `\notsim`: "derived here in full, not coded").
   **Stale.** `models/aerodynamics/barrowman.py::barrowman_coefficients` is coded (as the
   correct non-adapter helper, per §22 D3 — see §4) and has its own unit tests.
4. **`aerodynamics.tex:167`** (CFD/tabulated `\notsim`: "neither coded nor derived, blocked on
   data"). **Half-stale.** The scaffold (`models/aerodynamics/tabulated.py::TabulatedAero`) is
   coded and registered; only the real data behind it is still missing, which is the half of the
   claim that remains true.
5. **`atmosphere.tex:168`** (Speed of sound `\notsim`: "no coefficient model in the simulator
   takes a Mach number, there being no aerodynamics in it at all"). **Stale on both halves** — the
   coefficient models now take Mach (`FlowState.mach`, consumed at least by `TabulatedAero`), and
   `isa.py`/`wyoming_sounding.py` already compute `speed_of_sound` in their `AtmosphereState`.
6. **`atmosphere.tex:110`** (Thermo relations `\notsim`: "derived here, not coded: the coded
   constant entry states all three outright, so no simulated run ever has to close the set").
   **Stale.** Both ISA and Wyoming now derive `p_a`/`rho` from a temperature profile via exactly
   this relation.
7. **`atmosphere.tex:162`** (humidity `\restodo`: "Decide which of the two forms above the
   simulator carries, and what humidity input it expects"). **Stale as an open question** — the
   decision is already made and shipped: the virtual-temperature form, with mixing ratio as the
   input, is what both `isa.py` (N/A, dry-air only by design) and `wyoming_sounding.py` actually
   compute. The `\restodo` should read as resolved, not open.
8. **`mass.tex`, centre-of-mass subsubsection (`:27`-`:52`)**: carries **no `\notsim` marker at
   all**, unlike every neighbouring uncoded subsubsection in the same file. Verified not coded —
   no `x_m(t)` / `r_m(t)` computation exists anywhere in `models/mass/` or `dynamics/`. This is
   the one case in the whole audit of a gap with *no* marker rather than a *wrong* marker — worth
   flagging to whoever next edits `mass.tex`, since every sibling subsubsection in the same file
   does carry one.
9. Secondary (code docstring, not latex): `models/aerodynamics/tabulated.py`'s own module
   docstring still says "Unused by M1 (§5.4.1 is zero-lift/zero-drag by construction)" — also
   stale now that `flight.py` wires the generically-resolved `aerodynamics` family into every
   run, `TabulatedAero` included whenever a `Scenario` selects it. Not a latex/code mismatch, but
   an internal code-comment mismatch worth folding into the same stale-doc cleanup.

Markers that checked out as **accurate and current** (not exhaustively re-listed per family, see
§1-§4 tables): all of `gravity.tex`, all of `thrust.tex` (the best-maintained file — states exact
file paths and the wired/not-wired distinction directly), `aerodynamics.tex:224` (damping),
`atmosphere.tex:42`/`:73` (ISA/Wyoming "coded but not registered"), `atmosphere.tex:95`/`:188`
(projected-data/viscosity), all four wind-tier markers, `sensors.tex`, `actuation.tex`, and
`model-inventory.tex` in full.

## 10. Summary table

| Family | Variants in LaTeX | Coded | Registered | Gap type for the rest |
|---|---|---|---|---|
| Gravity | 6 (2 magnitude + 4 direction/field) | 2 | 2 | (b)/(c), none M1/D7-gated; numerical field declined by design |
| Mass | ~4 deliverables (total mass has 3 depletion sub-methods) | 2 of 3 depletion methods + 0 of 3 CoM/inertia deliverables | 0 (by design) | CoM: (c) no blocker, no marker; inertia (scalar+tensor): (a) M1/D7-gated |
| Thrust | 1 magnitude source + 2 refinements/variants + depletion (shared w/ Mass) + grain inertia + direction + noise + multi-motor = 9 | 5 of 9 (curve, pressure-corrected, 2 depletion methods, and the magnitude source itself) | 1 of those 5 (`constant`, for standalone use; curve read directly by `flight.py`) | grain inertia/direction/noise/multi-motor: all (a) M1/D7-gated |
| Aerodynamics | 7 (force/geometry machinery + linearized + Barrowman + CFD/tabulated + angles + damping) | 5 of 7 (force machinery, linearized, Barrowman helper, tabulated scaffold, angles partially) | 2 of those (linearized, tabulated) | damping: (a) M1/D7-gated; full CFD data: (b) blocked on data; general angle resolution: (a) M1/D7-gated |
| Atmosphere | 7 (4 data tiers + thermo + speed-of-sound + viscosity) | 5 of 7 (constant, ISA, Wyoming, thermo-inside-both, speed-of-sound-inside-both) | 1 of those 5 (`constant`) | projected/forecast: (b) no product chosen; viscosity: (c)/reserved, no consumer |
| Wind | 4 | 1 (zero) | 1 (zero) | nonzero-constant: (a) M1/D7-gated-ish + (c); analytical/real-data/vector-field: (b) blocked on data/terrain-table decisions |
| Sensors | 2 planned (ideal, noisy) | 0 | 0 | reserved name, no blocker beyond "no controller exists yet" (a)-adjacent |
| Actuation | 2 planned (ideal, first-order lag) | 0 | 0 | reserved name, explicitly tied to D7 (a) |

**Across the five active families with LaTeX derivations (gravity, mass, thrust, aerodynamics,
atmosphere), the great majority of still-uncoded variants are correctly gated by D7
(moment-equation/attitude-dependent physics: inertia, grain inertia, thrust direction/noise,
multi-motor, aero damping, general angle-of-attack resolution) or by a genuine open data/source
decision (gravity's radial/J2/geodetic chain's own research status, atmosphere's
projected-forecast and all three non-zero wind tiers, aero's CFD data). The two real "no blocker,
just not done" (c) gaps worth separately flagging are: mass's centre-of-mass travel (no `\notsim`
marker at all, see §9 item 8), and thrust's "plain data" depletion tier (no marker either, minor).
Two coded-but-unregistered pairs sit in a clean, well-documented "built, tested, deliberately not
wired yet" limbo: atmosphere's ISA/Wyoming tiers, and thrust's pressure-correction +
thrust-curve-coupled depletion — both correctly marked in the latex as such, and both blocked on
the same concrete (b) prerequisite: `rhs_point.py`'s drag callable needs an altitude argument
before an altitude-varying atmosphere tier can be registered without becoming silently wrong.**

