"""models/aerodynamics/barrowman.py: `barrowman_coefficients`, a pure L1 helper (§22 D3) -- the
component build-up of `aerodynamics.tex` lines 237-268, nose + fin set only. NOT part of
`AeroModel`'s protocol and NOT registered in `models/registry.py` (D3's resolution: this computes
the two numbers `models/aerodynamics/linearized.py::LinearizedAeroConfig` needs, `c_z_alpha` and
`x_cp`, from geometry rather than measurement -- it is not itself an adapter). Uses a fixture dict
local to this file, not `tests/data/demo_rocket.toml` -- this helper feeds `LinearizedAeroConfig`
construction, not `barrowman_coefficients` itself, which this test exercises directly and does
not need a full `Rocket`/`Scenario` fixture for.
"""

from __future__ import annotations

import math

from rocket_physics.models.aerodynamics.barrowman import barrowman_coefficients

# A small hand fixture, independent of any real vehicle: nose + 4 fins, body/fin-root diameter
# equal (0.05 m) so the fin-body interference factor has a simple value.
_NOSE_ONLY_GEOMETRY = {"reference_diameter": 0.05, "nose_length": 0.12}

_FINS_ONLY_GEOMETRY = {
    "reference_diameter": 0.05,
    "fin_count": 4.0,
    "fin_semispan": 0.05,
    "fin_root_chord": 0.08,
    "fin_tip_chord": 0.04,
    "fin_midchord_sweep_length": 0.02,
    "fin_root_radius": 0.025,
    "fin_station": 0.3,
}

_NOSE_AND_FINS_GEOMETRY = {**_NOSE_ONLY_GEOMETRY, **_FINS_ONLY_GEOMETRY}


def test_nose_alone_contributes_exactly_two_and_its_own_centre_of_pressure() -> None:
    # aerodynamics.tex line 248: "Any smooth pointed nose ... contributes exactly 2"; line 253:
    # x_bar = (2/3) * L_n for a cone.
    result = barrowman_coefficients(_NOSE_ONLY_GEOMETRY)
    assert math.isclose(result["c_z_alpha"], 2.0, rel_tol=1e-9)
    assert math.isclose(result["x_cp"], (2.0 / 3.0) * 0.12, rel_tol=1e-9)


def test_fins_alone_match_the_hand_worked_slope() -> None:
    # Hand-computed from aerodynamics.tex lines 257-263 with N=4, s=0.05, c_r=0.08, c_t=0.04,
    # l_m=0.02, r_t=0.025, d_ref=0.05:
    #   K_fb = 1 + r_t/(s+r_t) = 1.333333...
    #   num = K_fb * 4*N*(s/d_ref)**2 = 21.333333...
    #   den = 1 + sqrt(1 + (2*l_m/(c_r+c_t))**2) = 2.054093...
    #   c_z_alpha_fins = num/den = 10.385770250776277
    result = barrowman_coefficients(_FINS_ONLY_GEOMETRY)
    assert math.isclose(result["c_z_alpha"], 10.385770250776277, rel_tol=1e-9)
    assert math.isclose(result["x_cp"], 0.3, rel_tol=1e-9)  # the only contributor, at fin_station


def test_nose_and_fins_combine_as_a_slope_weighted_mean_station() -> None:
    # Hand-computed: nose slope 2.0 at x=0.08, fins slope 10.385770250776277 at x=0.3;
    # total = 12.385770250776277, x_cp = (2.0*0.08 + 10.385770250776277*0.3) / total.
    result = barrowman_coefficients(_NOSE_AND_FINS_GEOMETRY)
    assert math.isclose(result["c_z_alpha"], 12.385770250776277, rel_tol=1e-9)
    assert math.isclose(result["x_cp"], 0.26447536236412716, rel_tol=1e-9)


def test_empty_geometry_contributes_nothing_and_does_not_divide_by_zero() -> None:
    result = barrowman_coefficients({"reference_diameter": 0.05})
    assert result == {"c_z_alpha": 0.0, "x_cp": 0.0}
