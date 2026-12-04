# Models sweep notes (2026-12-04)

Sweep of `dev/docs/latex/models/*.tex` per three user instructions: (1) point of application
verification, (2) definition->equation->constants structure, (3) move analysis/consequence
content out of model sections per `appendix/conventions.tex`'s "definitions in the model
sections, consequences in the analysis". Plus a 4th item condensing atmosphere.tex's
over-verbose humidity/viscosity/wind-table paragraphs to gravity.tex's terse register.

## Item 1 -- point of application

- Verified `gravity.tex` (centre of mass, cited to `sec:systems-flight:application`), `thrust.tex`
  (nozzle exit station $x_e$), `aerodynamics.tex` (centre of pressure $x_{\text{cp}}$, explicit
  "acting at this fixed centre of pressure" in the force/moment subsubsection) all already state
  the point of application inline. No edit needed for item 1 anywhere.
- `mass.tex`, `atmosphere.tex` define no forces -- out of scope, confirmed.

## Item 2 -- definition -> equation -> constants structure

- Reviewed every real subsubsection of all five files. `gravity.tex`, `thrust.tex`'s magnitude
  subsubsection, and most of `mass.tex`/`aerodynamics.tex` already follow the shape; left them
  unchanged (mechanical reformatting was explicitly out of scope).
- `atmosphere.tex`: Sutherland's-law constants ($\mu_{\text{ref}}$, $T_{\text{ref}}$, $S$) and the
  water-vapour gas constant $R_v$ were used by name in the model section but not tabulated in
  `appendix/constants.tex`. Added a new `Humidity and viscosity constants` subsubsection/table
  there (`sec:appendix:constants:humidity-viscosity`) and pointed `atmosphere.tex`'s humidity and
  viscosity paragraphs at it instead of citing the standards inline a second time. First build
  attempt produced an overfull-hbox warning from the new table's long cell text; fixed by moving
  detail out of the table cells into the prose below it (same pattern the main constants table
  already uses with its itemize list) -- rebuilt clean.

## Item 3 -- analysis/consequence content moved out of the model sections

Two flagged candidates, plus others found on the full pass:

1. **`thrust.tex`, `model:thrust:grain` grain-monotonicity sentence** -- JUDGMENT: deleted outright
   rather than moved. `analysis/inertia.tex`'s `sec:analysis:inertia:causes` already states the
   general fact ("The first cause falls too, for every grain geometry..."), so the sentence in
   thrust.tex was redundant, not missing coverage.
2. **`gravity.tex`, `model:gravity:numerical` "Declined: ..." paragraph** -- JUDGMENT: moved. This
   is a quantitative justification for declining a model family, structurally identical to the six
   other `\emph{...}` justification paragraphs already living in
   `backlog/backlog.tex`'s `sec:backlog:gravity-selection` (which exists for exactly this purpose:
   "why the gravity models stop where they do"). Added as a seventh `\emph{Numerical field versus
   $J_2$.}` paragraph there. Left in gravity.tex: the scope statement (what the family is, why it's
   a vector field) and the forward-looking "if revisited, EGM2008" note, which is plain scope, not
   consequence.
3. **`thrust.tex`, `model:thrust:magnitude` ambient-pressure correction**: "Thrust rises as
   $p_{\text{a}}$ falls: a nozzle exhausting into thinner air loses less of its exit-plane momentum
   to back pressure" -- a monotonicity/behaviour claim with no existing analysis coverage. Moved to
   a new `analysis/analysis.tex` subsection `Thrust-curve consequences` (`sec:analysis:thrust`);
   left a one-sentence pointer in thrust.tex. Left in place: "$p_{\text{a}}$ comes from the
   atmosphere model... which is what makes this correction dynamic rather than static" -- judged as
   a scope/coupling statement about the model's own structure, not a flight-behaviour consequence.
4. **`thrust.tex`, `model:thrust:depletion` thrust-curve-coupled paragraph**: "Depletion now follows
   the shape of the curve: fast through the ignition transient..., slow through tail-off" -- moved
   to the same new `sec:analysis:thrust` subsection, pointer left in its place.
5. **`aerodynamics.tex`, `model:aerodynamics:force`**: the fin-cant/roll-equilibrium and
   crosswind/weathercocking sentences ("A fin cant angle $\delta_c$ drives a steady roll rate...";
   "the resulting $A_y$... turns the nose into the relative wind") -- behaviour consequences with no
   existing coverage (roll equilibrium) or a yaw-plane generalisation of pitch-plane weathercocking
   that *is* covered, in the pitch plane only, by `analysis/analysis.tex`'s `sec:analysis:stability`
   ("the vehicle weathercocks into the relative wind"). Moved both to a new `analysis/analysis.tex`
   subsection `Roll equilibrium and off-axis weathercocking` (`sec:analysis:roll`), which also notes
   the crosswind mechanism is the general case of the pitch-plane one `sec:analysis:stability`
   already derives. Pointer left in aerodynamics.tex.
6. **`aerodynamics.tex`, `model:aerodynamics:damping`**: "A statically stable vehicle with no
   damping still oscillates; damping is what makes the oscillation decay rather than persist or
   grow" -- near-verbatim duplicate of `sec:analysis:stability`'s own damping-decay discussion.
   Trimmed to a one-sentence pointer; no new analysis content needed, it was already there.
7. **`mass.tex`, `model:mass:cm`**: the monotonicity-and-bound paragraph ("With $x_p$ fixed the
   history is also monotone... never crossing $x_p$... A travelling $x_p$ is the only thing that can
   break the monotonicity...") -- a textbook instance of the convention's own "monotonicity"
   example, stated directly in the model section. `analysis/metrics.tex`'s static-margin
   subsubsection already *cites* this fact from `model:mass:cm` without deriving it, confirming the
   argument belongs there. Moved the full monotonicity/bound argument into
   `sec:analysis:metrics:static-margin` (inserted right after the existing "whenever that history is
   monotone" sentence, which previously asserted the conclusion without the argument for it); left
   the excursion identity $\zeta(x_p - x_s)$ itself in mass.tex (a plain formula, still needed by
   the `\restodo{}` right after it) with a one-sentence pointer to the moved argument.

No other instances found on the full pass of all five files; the remaining explanatory passages
(e.g. aerodynamics.tex's Barrowman-method limitations, the J2-truncation justification, the
static/damping moment term labels) are scope/definition statements about what the equations
assume or mean, not claims about real-flight behaviour, and were left alone.

## Item 4 -- condensing atmosphere.tex to gravity.tex's terse register

- Humidity paragraph: dropped the derivation-chain narration ("derived there from the moist-air
  form of the ideal gas law... by discarding $O(w^2)$ terms") and the "follows the same derivation
  chain rather than standing as a separate statement" framing; kept the 0.608-vs-0.61 precision
  note and the $e$/$\varepsilon$ definitions needed by the exact-form equation, as one terse clause
  each.
- Viscosity paragraph: dropped the erratum-story narration ("confirmed against ISO 2533:1975 and
  against USSA-1976's own running text and main tables, which use 110.4 K throughout -- not a
  second value for $S$"); kept the erratum fact and which value is correct, in one clause, now
  citing the new constants-table entry for the values themselves instead of restating sources
  inline.
- Wind terrain-table paragraph: judged similarly over-explained relative to gravity.tex's register
  (multi-sentence narration of three sources' disagreement) and condensed to two short sentences,
  keeping the $z_g$ definition, Davenport's caveat, and the factor-3--4 disagreement with its
  sources and numbers, dropping only the connective narration.
- Left every `\restodo{}` in atmosphere.tex untouched, as instructed.

## Build and checks

- `latexmk -pdf main.tex` from `dev/docs/latex/`: clean, only the expected
  `model:actuation` undefined-reference warning. (One transient overfull-hbox warning from the new
  constants table was fixed before the final build, see Item 2 above.)
- `python tools/check_model_docs.py`: exit 0, no output.
- `python -m pytest tests/test_model_docs.py`: 19 passed.

Files touched: `models/gravity.tex`, `models/thrust.tex`, `models/mass.tex`,
`models/aerodynamics.tex`, `models/atmosphere.tex`, `analysis/analysis.tex`,
`analysis/metrics.tex`, `backlog/backlog.tex`, `appendix/constants.tex`.
`models/wind.tex`, `models/actuation.tex`, `models/sensors.tex` not touched (per instructions).
