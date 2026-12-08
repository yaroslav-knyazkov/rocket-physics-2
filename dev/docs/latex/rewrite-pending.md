# Rewrite pending — deferred items

Running log of items deliberately left open during the prose-trimming rewrite pass of
`dev/docs/latex/`. Collected here for a final cross-file "does everything still hold
together" pass once all sections are done. Not a report — short entries only.

## `sec:systems-flight:forces` (systems/flight.tex, "Force and moment assembly")

- **Deferred #1 — possible aero-moment double count.** The new equation decomposes the
  aerodynamic moment as `(r_p - r_m) x F_aero + M_aero`, but `models/aerodynamics.tex`'s
  `C_{m_alpha} = -C_{Z_alpha} * SM` (linearized subsubsection,
  `\label{model:aerodynamics:linearized}`) already encodes that same lever-arm contribution
  inside `M_aero`. Flagged by the reviewer 2026-12-08; user said keep as-is for now
  ("it's valid"). Revisit at the final principles pass.
- **Deferred #2 — lost symbol-to-model mapping.** The old per-force itemised list
  (symbol -> point of application -> citation to the model section supplying it, one per
  force/moment) was replaced by a short prose sentence that drops the per-symbol model
  citations. Decide at the final pass whether that symbol <-> model-section mapping needs
  to live somewhere.
- **Deferred #3 — undeclared / inconsistent point symbols.** `\bm{r}_t`, `\bm{r}_m`,
  `\bm{r}_p` (new in this equation) have no `\nomenclature` entries and do not match the
  point names used in `thrust.tex` (`\bm{r}_k` / `\bm{r}_1`, `\bm{r}_{\text{cm}}`) or
  `aerodynamics.tex` (`x_{\text{cp}}`). User said keep the names; nomenclature entries are
  still missing. Revisit at the final pass.
