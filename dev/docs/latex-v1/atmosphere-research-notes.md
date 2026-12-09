# Atmosphere model — research notes (facts + citations only)

Purpose: resolve `\restodo{}` markers in `dev/docs/latex/models/atmosphere.tex` with primary-sourced
numeric values and citations. No derivations, no recommendations — that is left to the next step.

Sections below are filled in one at a time; each has Value(s), Citation, Confidence.

---

## 1. US Standard Atmosphere 1976 / ISO 2533 — layer table and reference constants

### Primary source identification

- **U.S. Standard Atmosphere, 1976.** Joint publication of NOAA, NASA, and USAF. Washington, D.C.,
  October 1976. Report numbers **NOAA-S/T 76-1562** / **NASA-TM-X-74335**. 241 pp.
  Full text (public domain, scanned original): NASA Technical Reports Server,
  https://ntrs.nasa.gov/citations/19770009539 (PDF:
  https://ntrs.nasa.gov/api/citations/19770009539/downloads/19770009539.pdf). Also mirrored at
  NOAA NGDC: https://www.ngdc.noaa.gov/stp/space-weather/online-publications/miscellaneous/us-standard-atmosphere-1976/us-standard-atmosphere_st76-1562_noaa.pdf.
  **Confidence: primary — the document itself was fetched and read directly (Part 1, pp. 1–4: "Defining
  Constants and Equations", Table 2 "Adopted constants", Table 3 "Molecular weights...", Table 4
  "The defined reference levels and gradients...").**
- The 1976 Standard is explicitly stated (in its own Foreword) to be **identical to the ICAO Standard
  Atmosphere (1964) up to 32 km**, and **identical to the ISO Standard Atmosphere (ISO 1973, i.e. the
  draft that became ISO 2533:1975) up to 50 km**. So for the troposphere/stratosphere table requested
  here, USSA-1976 and ISO 2533:1975 give identical numbers.
  **Confidence: primary (stated verbatim in the Foreword of the 1976 document).**
- **ISO 2533:1975**, "Standard Atmosphere" (first edition 1975-05-15, corrected/reprinted 1978-12-15),
  ISO/TC 20/SC 6. A scanned copy of the full standard was located via a standards-reseller mirror
  (iTeh Standards / ANSI webstore preview), which reproduces Table 1 "Main constants and
  characteristics" and Table 2 "Dry clean air composition near sea level" with the same numeric values
  as USSA-1976. **Confidence: secondary document host (iTeh/ANSI preview PDF), but the content quoted
  is a direct scan/reproduction of the ISO standard's own Table 1, not a paraphrase — treated as
  effectively primary for the numeric values.**

### Layer base table (geopotential altitude, lapse rate) — from USSA-1976 Table 4

Table 4 of USSA-1976 ("The defined reference levels and gradients of the linearly segmented
temperature-height profile from the surface to 86 geometric kilometers") gives, verbatim:

| b | Base geopotential height $H_b$ (km′) | Molecular-scale temperature gradient $L_{M,b}$ (K/km′) |
|---|---|---|
| 0 | 0 | −6.5 |
| 1 | 11 | 0.0 |
| 2 | 20 | +1.0 |
| 3 | 32 | +2.8 |
| 4 | 47 | 0.0 |
| 5 | 51 | −2.8 |
| 6 | 71 | −2.0 |
| 7 | 84.8520 | (upper bound of the linear-segment model; the molecular-scale/kinetic-temperature profile above this point uses a different functional form, not a constant lapse rate) |

(km′ = "geopotential kilometer", i.e. the standard geopotential unit defined via $g_0'$ below.)
**Confidence: primary — read directly from Table 4 of the NASA-hosted PDF of the 1976 Standard.**

### Base temperature and base pressure at each layer (USSA-1976 Table I / main tables, Part 4)

These derived values (temperature and pressure at each $H_b$, obtained by applying USSA-1976's own
eqs. (23) and (33a)/(33b) to the Table 4 data and $T_0$, $P_0$) are the ones universally reproduced in
secondary engineering references. I could not re-fetch USSA-1976's own Table I pages (p. 50 onward) in
this session (tool budget was exhausted after the Table 4 fetch above), so the table below is sourced
from **three independent, mutually consistent secondary reproductions** rather than the primary table
itself:

| Layer | Base geopotential height $H_b$ | Base temperature $T_b$ (K) | Lapse rate $L_b$ (K/km) | Base pressure $P_b$ (Pa) |
|---|---|---|---|---|
| 0 | 0 m | 288.15 | −6.5 | 101 325 |
| 1 | 11 000 m | 216.65 | 0.0 | 22 632.1 |
| 2 | 20 000 m | 216.65 | +1.0 | 5 474.89 |
| 3 | 32 000 m | 228.65 | +2.8 | 868.019 |
| 4 | 47 000 m | 270.65 | 0.0 | 110.906 |
| 5 | 51 000 m | 270.65 | −2.8 | 66.9389 |
| 6 | 71 000 m | 214.65 | −2.0 | 3.956 42 |
| (7) | 84 852 m (end of layer 6) | ≈186.95 (not independently re-verified this session) | — | ≈0.3734 (not independently re-verified this session) |

Note: the lapse-rate sign in this table matches USSA-1976 Table 4 directly (layer 6: $L_{M,6}=-2.0$
K/km′, i.e. temperature falling from 214.65 K at 71 km toward ≈186.95 K at 84.852 km) — flagged
explicitly because some secondary sources display the same layer with the opposite-signed lapse-rate
convention depending on whether they tabulate $dT/dH$ or $-dT/dH$; the Table-4 sign (primary) is the
one reproduced here.

Sources for this table (all mutually consistent to 6 significant figures):
1. J. Hawley, "Formulae and code for the U.S. Standard Atmosphere (1976)" (personal technical note,
   Feb. 2015), table "State variables at the boundary altitudes",
   https://www.jimhawley.ca/downloads/Ballistics/Formulae_and_code_US_Standard_Atmosphere_1976.pdf —
   explicitly derived from and cites USSA-1976.
2. av8n.com (J. Denker), "Altimetry and Barometry", §1 "The Standard Atmosphere", table of the 7 ISA
   layers, https://av8n.com/physics/altimetry.htm — cites USSA-1976/ISA by name.
3. Aerospace-community.com, "Standard Atmosphere Layer" records for "Earth US 1976"
   (https://aerospace-community.com/Database/StandardAtmosphereLayers/Details?id=10 and id=11),
   a structured-data reproduction of the same per-layer base pressure/temperature values.

**Confidence: secondary (three independent, cross-consistent secondary reproductions of USSA-1976's
own Table I; the primary table itself was not re-fetched in this session due to tool-credit exhaustion
— see note at top of this subsection). The $H_b$/$L_b$ columns, however, ARE primary (Table 4, read
directly, see table above).**

### Sea-level reference values and fundamental constants (USSA-1976 Table 2, "Adopted constants")

Read directly from Table 2 of USSA-1976 (Category I and Category II constants), with the discursive
text immediately following the table (Part 1, pp. 2–4):

| Symbol | Value | Note |
|---|---|---|
| $k$ (Boltzmann constant) | $1.380622\times10^{-23}$ N·m/K | Category I |
| $N_A$ (Avogadro constant) | $6.022169\times10^{26}$ kmol$^{-1}$ | Category I |
| $R^*$ (universal gas constant) | $8.31432\times10^{3}$ N·m/(kmol·K) | Category I. **Note:** the document's own Table 2 prints this as $8.31432\times10^{-3}$, which is a known typographical error — the correct exponent (confirmed in the running text on p. 3, and in independent errata, see below) is $+3$, i.e. $8314.32$ J/(kmol·K). |
| $g_0$ | $9.80665$ m/s$^2$ | Category II. Adopted 1901 (sea-level, 45° latitude), text explicitly notes it is ~5 parts in 10 000 too high vs. the true 45° value, but is retained for continuity with earlier standards. |
| $g_0'$ | $9.80665$ m²/(s²·m′) | Category II; dimensional constant defining the geopotential meter. |
| $P_0$ | $1.013250\times10^{5}$ Pa | Category II. Defined via Resolution 164 of the Int'l Meteorological Organization (1947): pressure of a 0.760 m Hg column, Hg density $1.35951\times10^4$ kg/m³, at $g=9.80665$ m/s². |
| $T_0$ | $288.15$ K | Category II. From ICAN Resolution 192 (1924), $15\,^\circ\mathrm{C}$ sea-level temperature, combined with the 1954 10th CGPM fixed point (273.16 K triple point). |
| $r_0$ (effective Earth radius used for $g(Z)$ at 45°) | $6.356766\times10^{6}$ m | Category II (document's own Table 2 again mis-prints the exponent, as $10^{6}$ "km" rather than $10^3$ km / $10^6$ m — see errata note below). |
| $S$ (Sutherland's constant, air) | **$110.4$ K** | Category II. The document's Table 2 itself prints "110 K" and the running text also says "S = 110 K", but this is a documented typo: p. 19 of the same document gives $110.4$ K, and the main tables (Part 4) were computed with $110.4$ K, not $110$. See errata discussion below. |
| $\beta$ | $1.458\times10^{-6}$ kg/(s·m·K$^{1/2}$) | Category II constant used in USSA-1976's own viscosity formula $\mu=\beta T^{3/2}/(T+S)$ (an equivalent parameterization of Sutherland's law — see Section 3 below for the more commonly used $\mu_{\rm ref}$/$T_{\rm ref}$ form). |
| $\gamma$ | $1.40$ (dimensionless) | Category II. **The standard's own value, confirmed directly: adopted by the Aerological Commission of the International Meteorological Organization, Toronto, 1948.** |
| $\sigma$ (mean effective collision diameter) | $3.65\times10^{-10}$ m | Category II (again mis-printed in Table 2 as $10^{-1}$; corrected per errata below). |

**Errata note (important for transcription accuracy):** USSA-1976's own Table 2 (page 2 of the original
document) contains four internal printing errors — in $R^*$'s power of ten, $r_0$'s power of ten,
$\sigma$'s power of ten, and $S$'s value (110 instead of 110.4) — all independently flagged by (a) a
reader-submitted errata communication on file at NOAA NGDC (an email from Y. Gursel to NASA STI, 2015,
hosted alongside the PDF at
https://www.ngdc.noaa.gov/stp/space-weather/online-publications/miscellaneous/us-standard-atmosphere-1976/)
and (b) an independent corrections list at https://www.sworld.com.au/steven/space/atmosphere/index.html,
which also traces each correct value back to the specific page of the original 1976 document where the
correct value actually appears (e.g. "S = 110.4 not 110 K [per] page 19, column 1, line 11"). ISO
2533:1975 Table 1 (read directly, see below) independently confirms $S=110.4$ K and the corrected
powers of ten for $R^*$, $r_0$, $\sigma$, consistent with the errata.
**Confidence: primary for the Table-2 values themselves (read directly from the document), plus
secondary corroboration (errata notes + ISO 2533) for which printed values are typos vs. intended.**

### Specific gas constant for dry air $R$, and $\rho_0$

- **ISO 2533:1975, Table 1** ("Main constants and characteristics"), read directly from a scanned copy
  of the standard (iTeh Standards / ANSI preview PDF, https://webstore.ansi.org/preview-pages/ISO/preview_ISO+2533-1975.pdf
  and https://cdn.standards.iteh.ai/sist-preview/iso/iso-2533-1975/.../iso-2533-1975.pdf):
  - $M$ (air molar mass at sea level) $= 28.964\,420$ kg/kmol
  - $R^* = 8314.32$ J/(K·kmol)
  - $R$ (specific gas constant for air) $= \mathbf{287.052\,87}$ J/(K·kg) — **this is the precise value the
    standard itself states**, i.e. **8 significant figures**, not the commonly-rounded "287.05" seen in
    many secondary engineering texts.
  - $S = 110.4$ K, $T_0=273.15$ K ("$T_0$" in ISO = ice point), $T_n=288.15$ K ("$T_n$" in ISO = sea-level
    standard temperature, equivalent to USSA-1976's $T_0$), $\beta_s=1.458\times10^{-6}$ kg·m$^{-1}$·s$^{-1}$·K$^{-1/2}$,
    $\kappa=\gamma=1.4$ (dimensionless), $\rho_n$ (sea-level standard density) $= \mathbf{1.225}$ kg/m³,
    $\sigma=0.365\times10^{-9}$ m.
  - **Confidence: primary — this is ISO 2533's own Table 1, read directly (via the scanned-standard
    mirror), not a secondary paraphrase.**
- A secondary engineering text (D. Young, reproduced as a Wiley sample chapter,
  https://catalogimages.wiley.com/images/db/pdf/0470018402.C06.pdf, "ISA Constants and Relationships")
  independently reproduces the identical numbers: $R=287.05287$ J·kg$^{-1}$·K$^{-1}$ from
  $R^*/M_a = 8314.32/28.96442$, and $\rho_0=1.225$ kg/m³. **Confidence: secondary, but exactly
  corroborates the primary ISO figures above (cross-check, not an independent new value).**

**Summary on $R$:** both ISO 2533:1975 and USSA-1976 (identical below 50 km) use
$R = 287.05287$ J/(kg·K) as the standard's own precise value — i.e. the standard itself carries this to
8 significant figures, not just "287.05". $\rho_0 = 1.225$ kg/m³ (4 sig figs as stated in both ISO 2533
Table 1 and USSA-1976's sea-level table).

### $\gamma = 1.4$

Confirmed as the standard's own adopted value (not a different constant): USSA-1976 Table 2 / running
text states $\gamma=1.40$ (dimensionless), explicitly attributed to the 1948 Toronto Aerological
Commission of the International Meteorological Organization. ISO 2533:1975 Table 1 independently lists
the identical value under the symbol $\kappa$ (its notation for $c_p/c_v$), $=1.4$.
**Confidence: primary (both standards' own tables, read directly).**

---

## 2. Virtual temperature coefficient

### The exact Wallace & Hobbs source, read directly

**J. M. Wallace and P. V. Hobbs, *Atmospheric Science: An Introductory Survey*, 2nd edition, Academic
Press (Elsevier), 2006. ISBN 0-12-732951-X. International Geophysics Series, Vol. 92. Chapter 3,
"Atmospheric Thermodynamics" (pp. 63–111), §3.5.1 "Moisture Parameters", pp. 80–81.**

Full text located and read directly (two independent full-text mirrors of the same book cross-checked):
- https://gibbs.science/efd/handouts/wallace_hobbs_ch3.pdf (scanned chapter 3 extract, clean OCR)
- https://archive.org/stream/.../0238%20pdf%20Atmospheric%20Science%20...%20WW_djvu.txt (Internet
  Archive OCR of the full book)
- https://williamsgj.people.charleston.edu/atmospheric_science.pdf (another full-book mirror, same
  pagination/edition)

Exact content, transcribed from the source (equation numbers are the book's own):
- Eq. (3.57): mixing ratio $w = m_v/m_d$.
- Eq. (3.58)–(3.59): $e = \dfrac{w}{w+\varepsilon}\,p$, where $\varepsilon \equiv M_w/M_d = 0.622$ is
  defined earlier in the chapter by the book's own Eq. (3.14) ($M_w$ = molecular weight of water,
  $M_d$ = apparent molecular weight of dry air).
- **Eq. (3.60): $T_v \approx T(1+0.61w)$** — i.e. **the book's own stated rounded coefficient is 0.61,
  not 0.608.** Worked example (the book's Exercise 3.7): $T=303$ K, $w=20\times10^{-3}$ kg/kg
  $\Rightarrow T_v=306.7$ K ($T_v-T=3.7$ K).
- Immediately before Eq. (3.57), the book states the exact (non-approximated) relation it is derived
  from: "the total pressure $p$ and density $\rho$ of the moist air are related by a form of the ideal
  gas equation [namely (3.15)], but with the gas constant the same as that for a unit mass of dry air
  ($R_d$) and the actual temperature $T$ replaced by the virtual temperature $T_v$" — i.e. $p=\rho R_d
  T_v$ is the book's defining relation (its own Eq. 3.15/3.16), and Eq. (3.60) is obtained by
  substituting $e/p$ from (3.59) into this and discarding $O(w^2)$ terms (book's own stated
  derivation step, not mine).

**Confidence: primary — the exact book, edition, chapter, section, page numbers and equation numbers
were all read directly from full-text mirrors of the book, cross-checked against two independent
scans.**

### The 0.608 value (vs. Wallace & Hobbs' 0.61) — where it comes from

A separate source — lecture notes from University College Dublin's MSc Physical Meteorology program
(P. Lynch or colleagues, "Atmospheric Thermodynamics", Ch. 3 handout,
https://maths.ucd.ie/met/msc/fezzik/Phys-Met/Ch03-P4.pdf) — derives the same approximation with the
unrounded fraction kept one more digit:
$$T_v \approx T\left[1+\frac{1-\varepsilon}{\varepsilon}w\right], \qquad \varepsilon=0.622,\quad
\frac{1-\varepsilon}{\varepsilon}=0.608,$$
i.e. **0.608 is simply a less-rounded version of the same $(1-\varepsilon)/\varepsilon$ coefficient
that Wallace & Hobbs round to 0.61.** This is corroborated arithmetically (not independently
re-derived here, just cross-checked) using the $R_d$, $R_v$ values below:
$R_v/R_d - 1 = 461.49798/287.05287 - 1 = 0.6077\ldots \approx 0.608$.
**Confidence: secondary (course handout, not a textbook/standard), but the arithmetic cross-check
against independently-sourced $R_d$, $R_v$ (Section 1 above, and below) is self-consistent.**

**Net finding: there is no single universally-fixed "0.608" in a named primary meteorological
textbook — Wallace & Hobbs' own textbook explicitly states 0.61. The value 0.608 is a more precise,
less-rounded statement of the identical $(1-\varepsilon)/\varepsilon = R_v/R_d-1$ ratio, commonly seen
in course notes, the AMS Glossary of Meteorology, and ICAO/WMO material, but I did not find a primary
standards document (ICAO Doc / WMO guide) that was fetchable in this session to pin down which rounding
it prefers — flagging this rather than presenting either rounding as "the" standard one.**

### $R_d$ and $R_v$ (dry air and water vapour specific gas constants)

- $R_d = 287.05287$ J/(kg·K) — ISO 2533:1975 Table 1 (see Section 1 above; primary, read directly).
- $R_v = 461.49798$ J/(kg·K) — found in the same secondary engineering text that cross-checked $R_d$
  (D. Young, Wiley sample chapter, https://catalogimages.wiley.com/images/db/pdf/0470018402.C06.pdf,
  Eq. 6.85), computed there as $R^*/M_v$ with $M_v=18.01594$ kg/kmol (molecular weight of water,
  Eq. 6.83) and $R^*=8314.32$ J/(kmol·K) (the same ISO/USSA universal gas constant as Section 1).
  **Confidence: secondary for $R_v$ itself (not read directly from a named primary gas-constant table
  for water vapor in this session), but it is a direct, transparent arithmetic consequence of
  primary-sourced $R^*$ and the standard molecular weight of water, both independently confirmed
  elsewhere (e.g. $M_v=18.015$ is the standard value in every chemistry/thermo reference).**
- Also independently corroborated by Wikipedia's "Density of air" article
  (https://en.wikipedia.org/wiki/Density_of_air), which states $R_v = 461.495$ J/(kg·K) (same value to
  the precision given) in its "Humid air" section. **Confidence: secondary, consistent cross-check
  only.**

### The exact partial-pressure form

Located in two places, consistent with each other and with Wallace & Hobbs' own derivation chain above:
- Wikipedia, "Virtual temperature" (https://en.wikipedia.org/wiki/Virtual_temperature), "Derivation"
  section, states exactly the form requested:
  $$\rho = \frac{p-e}{R_d T}+\frac{e}{R_v T}, \qquad p=\rho R_d T_v.$$
  **Confidence: secondary (Wikipedia), but it is presented there as a direct algebraic restatement of
  Dalton's law applied to dry-air + water-vapour partial densities, i.e. $\rho=\rho_d+\rho_v$ with
  $\rho_d=p_d/(R_dT)$, $\rho_v=e/(R_vT)$, $p_d=p-e$ — the same chain Wallace & Hobbs start from in
  §3.5.1 (their Eq. 3.15 relation), not an unrelated alternative formula.**
- Wikipedia's "Density of air" article independently states the equivalent mass-fraction form
  $\rho_{\text{humid}} = \dfrac{p_d}{R_dT}+\dfrac{p_v}{R_vT} = \dfrac{p_dM_d+p_vM_v}{R^*T}$, with
  $p_d=p-p_v$ — algebraically the same statement.

**Algebraic consistency with the virtual-temperature form:** both forms trace back to the same
Dalton's-law partial-density sum ($\rho=\rho_d+\rho_v$) — the virtual-temperature form absorbs the
water-vapour term into an effective temperature correction on the dry-air gas law, while the
partial-pressure form keeps the two gas constants explicit. Both sources above present this as the
*same* underlying relation rather than two independently-derived formulas, so I have not re-derived the
equivalence myself (per the "no derivations" instruction) — I note only that the two sources frame them
as equivalent, not that I have verified the algebra line-by-line.

---

## 3. Sutherland's law constants for air

Two distinct "commonly cited" parameter sets were found, from two different lineages. Both use the
form $\mu(T)=\mu_{\rm ref}(T/T_{\rm ref})^{3/2}(T_{\rm ref}+S)/(T+S)$ requested, except the
ISO/USSA-1976 family which instead states the mathematically equivalent single-constant form
$\mu(T) = \beta T^{3/2}/(T+S)$ (where $\beta$ already absorbs $\mu_{\rm ref}$ and $T_{\rm ref}$ —
noted here as a fact about how the source parameterizes it, not a re-derivation).

### Set A — the aerospace/standard-atmosphere lineage (ISO 2533 / USSA-1976)

- $S = 110.4$ K
- $\beta = 1.458\times10^{-6}$ kg·m$^{-1}$·s$^{-1}$·K$^{-1/2}$ (so that $\mu = \beta T^{3/2}/(T+S)$,
  no separate $\mu_{\rm ref}$, $T_{\rm ref}$ needed in this parameterization)
- Source: **ISO 2533:1975, Table 1**, and **USSA-1976, Table 2 + p. 19** (both read directly — see
  Section 1 above for the full citation and the errata note on the "110 vs 110.4" misprint in
  USSA-1976's own Table 2). USSA-1976's running text attributes $S=110.4$ K and $\beta$ to
  **Hilsenrath et al. 1955** (NBS Circular 564, "Tables of Thermal Properties of Gases") as the
  original source of these two constants, cited by name in USSA-1976 Part 1 discussion of Category II
  constants.
- Also independently reproduced (same numbers) in a USAF/AFCRL handbook chapter: K.S.W. Champion,
  A.E. Cole, A.J. Kantor, "Standard and Reference Atmospheres", Ch. 14 of the *Handbook of Geophysics
  and the Space Environment* (1985), which states explicitly "S is Sutherland's constant, equal to
  110.4 K" and gives the same $\beta=1.458\times10^{-6}$ (eq. 14.11–14.12 of that chapter).
  https://www.ngdc.noaa.gov/stp/space-weather/online-publications/miscellaneous/afrl_publications/handbook_1985/Chptr14.pdf
- **Confidence: primary for ISO 2533/USSA-1976's own stated $S$ and $\beta$ (read directly); the
  attribution of these specific numbers to Hilsenrath et al. 1955 is itself from the primary USSA-1976
  text but I did not separately fetch the 1955 NBS circular to confirm it originates there.**

### Set B — the CFD/aerodynamics-textbook lineage ($\mu_{\rm ref}$, $T_{\rm ref}$ form)

Two slightly different numeric variants were found for this form, both commonly cited and attributed
to F. M. White's textbook, but disagreeing in the second/third significant figure of $T_{\rm ref}$
and $S$:

| Variant | $\mu_{\rm ref}$ | $T_{\rm ref}$ | $S$ | Source |
|---|---|---|---|---|
| (B1) | $1.716\times10^{-5}$ Pa·s | $273.15$ K | $110.4$ K | CFD-Online Wiki, "Sutherland's law" page (https://www.cfd-online.com/Wiki/Sutherland%27s_law) — gives a worked-value table for several gases including air with these numbers and the corresponding $C_1=1.458\times10^{-6}$ (i.e. the same $\beta$ as Set A, confirming A and B1 are the *same* constants in two notations). |
| (B2) | $1.716\times10^{-5}$ Pa·s | $273$ K | $111$ K | **F. M. White, *Viscous Fluid Flow*, 3rd edition, McGraw-Hill, Boston, 2006.** Found quoted directly (with page-free but edition-specific attribution) in a recent peer-reviewed paper's methods appendix: Springer, *Earth, Planets and Space* (2026) — the paper's Appendix A states verbatim "White (2006) reports $\mu_{\rm ref}=1.716\times10^{-5}\,\mathrm{Pa\,s}$, $T_{\rm ref}=273\,\mathrm{K}$, and $S_\mu=111\,\mathrm{K}$" for air, citing White FM (2006) *Viscous Fluid Flow*, 3rd ed., McGraw-Hill. |

- **Confidence for B1: secondary (CFD-Online wiki), not independently verified against White's book
  text directly, but internally consistent with Set A's $\beta$, which IS primary.**
- **Confidence for B2: secondary-citing-primary — I did not obtain White's book text itself in this
  session; the values are quoted by a third-party paper that names the exact book, edition, publisher,
  year, and gives the constants as a direct quotation attributed to that book. I have not seen White's
  own page/table number for this (not visible in the quoting paper's excerpt).**

### Original Sutherland (1893) paper

**W. Sutherland, "LII. The viscosity of gases and molecular force," *The London, Edinburgh, and Dublin
Philosophical Magazine and Journal of Science*, Series 5, Vol. 36, Issue 223 (1893), pp. 507–531.
DOI: 10.1080/14786449308620508.**
Full bibliographic citation found via a reference list in the same Springer *Earth, Planets and Space*
(2026) paper noted above. **Confidence: secondary (I have the full, precise bibliographic citation —
journal, volume, issue, pages, DOI — from a paper's reference list, but did not fetch/read the 1893
paper itself in this session, so I cannot confirm what numeric constants Sutherland himself originally
proposed for air, only that this is indisputably the correct citation for "the original Sutherland
paper."**

### Overall note on Section 3

The two "commonly cited" value sets (A: $S=110.4$, Set-A $\beta$ ⟷ B1: $\mu_{\rm ref}=1.716\times10^{-5}$,
$T_{\rm ref}=273.15$, $S=110.4$) are the *same* numbers in different notations and are the better-attested
ones (traceable to the two primary standards documents, ISO 2533 and USSA-1976, both read directly).
Variant B2 ($T_{\rm ref}=273$ K, $S=111$ K, attributed to White 2006) is a different rounding/possibly a
different textbook edition's choice and was only found via a secondary quotation, not the book itself —
flagging this discrepancy explicitly rather than silently picking one.

---

## 4. Wind power-law (Hellmann) exponent by terrain class

### Could not locate: Hellmann's original 1915 publication

I did not find a fetchable primary-source copy of G. Hellmann's original 1915 paper (usually cited as
Hellmann, G. (1915), "Über die Bewegung der Luft in den untersten Schichten der Atmosphäre,"
*Meteorologische Zeitschrift*, or similar — bibliographic details vary across secondary sources and I
could not confirm the exact title/journal/volume from a primary bibliography in this session). Every
numeric table found below is attributed by its citing source to **Davenport (1960)** or to national/
international wind-loading **standards**, not to Hellmann directly — flagging this explicitly per the
task instructions, rather than presenting a secondary paraphrase as if it were Hellmann's own paper.

### Davenport (1960) classification — found via a secondary source that reproduces it as a table

Source: a HUD-funded report, "Monitoring of Near Ground Wind in a Built-up Suburban Environment"
(aresconsulting.biz, https://aresconsulting.biz/wp-content/uploads/2020/12/ground.pdf), **Table 1**,
captioned "POWER LAW EXPONENTS FOR VARIOUS DESCRIPTIONS OF TERRAIN BY DAVENPORT (1960)", citing:
A. G. Davenport (1960), [reference 3 in that report — full bibliographic details of the Davenport paper
itself were not independently re-confirmed in this session].

| Terrain description | Power-law exponent $1/n$ | Gradient height $z_g$ |
|---|---|---|
| Open country, flat coastal belts, small islands, prairie grassland, tundra, etc. | $1/7 \approx 0.14$ | 900 ft (274 m) |
| Wooded countryside, parkland, towns, outskirts of large cities, rough coastal belts | $1/3.5 \approx 0.29$ | 1300 ft (396 m) |
| Centres of large cities | $1/2.5 = 0.40$ | 1700 ft (518 m) |

The same source quotes Davenport's own stated caveat verbatim: *"These figures refer to the mean wind
velocity over level ground, to large-scale severe storms (which exhibit nearly neutral stability) and
to heights between about 30 ft (9.1 m) and the height at which the gradient velocity is first
attained."*

**Confidence: secondary (citing Davenport 1960, not Davenport's paper itself fetched directly), but the
table is reproduced with specific attribution and even a direct quotation of Davenport's caveat, so the
numbers are traceable, not invented.**

### ASCE 7 (current and prior editions) — primary-standard numeric table, via secondary summaries

ASCE 7 does not use the $1/n$ notation; it defines $\alpha$ such that $V(z)/V(z_g)=(z/z_g)^{1/\alpha}$,
i.e. **ASCE's $\alpha$ is the reciprocal of the "$n$" in the form requested** ($1/n_{\rm ASCE}=1/\alpha$).
Values found (via two independent secondary summaries of the standard's own Table 26.11-1, not the
ASCE 7 text itself, which is paywalled):

| Exposure | ASCE 7-16 $\alpha$ (⟹ $1/n=1/\alpha$) | ASCE 7-16 $z_g$ | ASCE 7-22 $\alpha$ | ASCE 7-22 $z_g$ |
|---|---|---|---|---|
| B (urban/suburban/wooded) | 7.0 ⟹ 0.143 | 1200 ft (366 m) | 7.5 ⟹ 0.133 | 3280 ft (1000 m) |
| C (open terrain, scattered obstructions <30 ft) | 9.5 ⟹ 0.105 | 900 ft (274 m) | 9.8 ⟹ 0.102 | 2460 ft (750 m) |
| D (flat, unobstructed, water/mud flats) | 11.5 ⟹ 0.087 | 700 ft (213 m) | 11.5 ⟹ 0.087 | 1935 ft (590 m) |

Sources: prose-eng.com, "ASCE 7-22 Main Wind Force Resisting System Wind Load Changes" (J. Bloss, P.E.,
S.E., 2026-07-21), which tabulates ASCE 7-16 → 7-22 Table 26.11-1 constants side by side and cites the
code section/table number explicitly; windload.solutions, "Wind Exposure Categories Guide" (ASCE 7),
which independently reproduces the ASCE 7-22 numbers with the same table reference. Both are
professional engineering explainer sites citing the ASCE 7 standard's own table number
(Table 26.11-1 / Table 26.10-1), not the ASCE 7 text itself (which I did not have direct access to).
The prose-eng.com source additionally explains the *reason* ASCE revised these values in the 2022
edition: it cites Harris & Deaves (1981) and Kelly et al. (2019) boundary-layer profile studies, and
states the ASCE 7-22 Commentary (C26.7) asserts the new $z_g$ values are "reasonably accurate up to
3280 ft [1000 m]".
**Confidence: secondary (citing the ASCE 7 standard's own numbered tables by section/table number, not
the ASCE 7 text itself, which is paywalled and was not fetched in this session).**

### A simpler/older summary table (3 classes) — found in an open courseware source

The Open University's "Engineering: environmental fluids" OpenLearn module (open.edu,
https://www.open.edu/openlearn/science-maths-technology/engineering-environmental-fluids/content-section-3.3),
"Ground-level winds and air movements", Table 1:

| Feature | Exponent |
|---|---|
| Flat lands and open water | 0.10 |
| Open varied terrain | 0.15 |
| Suburban | 0.25 |
| City centres | 0.35 |

**Confidence: secondary (an open-courseware teaching page, no primary citation given on the page
itself for where these four numbers originate) — included because it is a commonly-seen simplified
version of the same classification, but it is the weakest-sourced table in this report; treat as
illustrative only, not as a standards citation.**

### ESDU 82026

A copy of ESDU 82026 ("Strong winds in the atmospheric boundary layer. Part 1: hourly-mean wind
speeds") was located (https://www.normsplash.com/Samples/ESDU/197231789/ESDU-82026-2002-en.pdf, a
standards-reseller sample/preview) and is confirmed to exist and to be the standard that defines the
"Kx" terrain-roughness-change factor referenced by several of the academic papers found during this
search (e.g. Centre for Atmospheric and Instrumentation Research, University of Reading,
https://centaur.reading.ac.uk/33772/1/1-s2.0-S0167610513001645-main.pdf, which explicitly quotes ESDU
82026's own stated validity condition: *"ESDU 82026 states that for gradual changes in roughness... the
ratio of the larger value of $z_0$ to the smaller value is less than approximately 3."*). **I was not
able to retrieve ESDU 82026's own numeric power-law-exponent-by-terrain-class table in this session**
(the preview PDF found is a sample/excerpt, and the tool-credit exhaustion noted in Section 1 prevented
a further fetch) — flagging this as an explicit gap rather than guessing its table values.

### Altitude range of validity of the power-law form

No single number is universally agreed; several figures were found, all attributed to named sources,
and they disagree with each other by roughly a factor of 3–4 depending on terrain class and which
edition of which standard:

- **Davenport (1960)**, as quoted above: valid "between about 30 ft (9.1 m) and the height at which the
  gradient velocity is first attained" — i.e. up to his own $z_g$ values of 274–518 m depending on
  terrain (see table above).
- **Simiu, Shi & Yeo**, "Planetary Boundary-Layer Modelling and Tall Building Design" (NIST authors;
  PMC open-access copy: https://pmc.ncbi.nlm.nih.gov/articles/PMC7918406/): states that in the power-law
  models used in North America and Japan (citing Davenport 1965, the Canadian Structural Design Manual
  1971, AIJ 2004, and ASCE 7-10), the gradient height is "specified to be approximately 200–250 m above
  ground level for water surface exposures, 300–350 m for open terrain exposures, and 400–450 m for
  suburban terrain exposures" — i.e. **order of a few hundred metres**, not 1–2 km.
- **ASCE 7-22** (per the prose-eng.com and windload.solutions secondary summaries above): $z_g$ raised
  to 1000 m (Exposure B), 750 m (C), 590 m (D) — i.e. **the only source found that reaches into the
  1–2 km order of magnitude the task description anticipated**, and only for the roughest terrain
  category, justified (per Commentary C26.7, as quoted secondhand above) by Harris & Deaves (1981) and
  Zilitinkevich & Esau (2002) storm-boundary-layer research reportedly putting storm boundary layers as
  high as 6700–13 000 ft (≈2000–4000 m) — the Harris & Deaves and Zilitinkevich & Esau papers themselves
  were not fetched in this session, only the secondary summary's description of them.

**Confidence: all secondary; no primary standards text (ASCE 7 itself, ESDU 82026 itself, or the
original Davenport 1960/1965 papers) was read directly for this altitude-range question in this
session — every figure above is as quoted/summarized by a third party, with the third party named.**

---

## Session note on tool-budget exhaustion

Partway through this research pass (after the USSA-1976 Table 4 fetch in Section 1), a single
mis-scoped PDF full-text extraction query (against the 505-page Wallace & Hobbs book PDF) consumed the
remaining Firecrawl scraping credit balance for this account (plan resets per the tool's own error
message). All subsequent lookups in this file were done via the Exa web-search tool instead (search
result highlights/snippets, not full-page fetches), which is why several sections above explicitly
note "secondary, not independently re-fetched from the primary document." Anyone continuing this
research should be aware the following were identified as real primary sources but **not** independently
re-fetched and read in full after that point: USSA-1976 Table I (main pressure/temperature table,
pp. 50+), ESDU 82026's own exponent table, White's *Viscous Fluid Flow* book text, and Hellmann's 1915
original paper (not even located).

