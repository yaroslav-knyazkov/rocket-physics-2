"""models/atmosphere/isa.py: the ISA (troposphere-only) data-source tier.

Seam: `IsaTroposphere(IsaTroposphereConfig()).state(altitude) -> AtmosphereState`, carrying
density, ambient pressure and ambient temperature all at once (atmosphere.tex's ISA paragraph:
temperature is the primitive, pressure and density follow from it by the hydrostatic/ideal-gas
relation).

The sea-level and h=5000/11000 expected values below are independently known reference numbers
(ISO 2533:1975 Table 1 sea-level values; the h=5000/11000 numbers were separately derived from
the atmosphere.tex formula with its own literal constants, in a standalone calculation, not by
reading this adapter's own output) -- not copied from `IsaTroposphere`'s implementation.
"""

import numpy as np

from rocket_physics.models.atmosphere.isa import IsaTroposphere, IsaTroposphereConfig
from rocket_physics.models.protocols import AtmosphereModel


def test_isa_troposphere_satisfies_the_atmosphere_model_protocol() -> None:
    adapter = IsaTroposphere(IsaTroposphereConfig())
    assert isinstance(adapter, AtmosphereModel)


def test_isa_troposphere_matches_the_iso_2533_sea_level_reference_values() -> None:
    # ISO 2533:1975 Table 1 (also constants.tex's own table): T0=288.15 K, p0=101325 Pa,
    # rho0=1.225 kg/m^3 at h=0 -- known reference values, not derived from this adapter.
    adapter = IsaTroposphere(IsaTroposphereConfig())
    state = adapter.state(np.array([0.0]))
    np.testing.assert_allclose(state.ambient_temperature, [288.15])
    np.testing.assert_allclose(state.ambient_pressure, [101325.0])
    np.testing.assert_allclose(state.density, [1.225], rtol=1e-6)


def test_isa_troposphere_sea_level_speed_of_sound_matches_the_standard_reference_value() -> None:
    # a = sqrt(gamma R T0), independently computed in a standalone calculation (not by calling
    # this adapter): sqrt(1.40 * 287.05287 * 288.15) = 340.293988... m/s -- matches the standard
    # reference figure of ~340.3 m/s quoted for sea-level ISA conditions.
    adapter = IsaTroposphere(IsaTroposphereConfig())
    state = adapter.state(np.array([0.0]))
    np.testing.assert_allclose(state.speed_of_sound, [340.293988026089], rtol=1e-9)
    np.testing.assert_allclose(state.speed_of_sound, [340.3], atol=0.05)


def test_isa_troposphere_matches_the_tropopause_boundary_reference_values() -> None:
    # h=11000 m is the troposphere/tropopause boundary, ISA layer 0's own top -- its temperature
    # (216.65 K) is the USSA-1976/ISO 2533:1975 layer-table base value for layer 1, an
    # independently published number (also in constants.tex's own layer table), and pressure/
    # density were separately computed from the atmosphere.tex formula in a standalone
    # calculation (not by calling this adapter): p=22632.04..., rho=0.363918...
    adapter = IsaTroposphere(IsaTroposphereConfig())
    state = adapter.state(np.array([11000.0]))
    np.testing.assert_allclose(state.ambient_temperature, [216.65])
    np.testing.assert_allclose(state.ambient_pressure, [22632.040095007793], rtol=1e-9)
    np.testing.assert_allclose(state.density, [0.3639176481016034], rtol=1e-9)
    # a = sqrt(1.40 * 287.05287 * 216.65), standalone calculation.
    np.testing.assert_allclose(state.speed_of_sound, [295.0694935090715], rtol=1e-9)


def test_isa_troposphere_matches_a_hand_computed_mid_troposphere_value() -> None:
    # h=5000 m, independently computed from the atmosphere.tex formula with its own literal
    # constants in a standalone calculation, not by calling this adapter.
    adapter = IsaTroposphere(IsaTroposphereConfig())
    state = adapter.state(np.array([5000.0]))
    np.testing.assert_allclose(state.ambient_temperature, [255.65])
    np.testing.assert_allclose(state.ambient_pressure, [54019.888188145786], rtol=1e-9)
    np.testing.assert_allclose(state.density, [0.736115547399152], rtol=1e-9)
    # a = sqrt(1.40 * 287.05287 * 255.65), standalone calculation.
    np.testing.assert_allclose(state.speed_of_sound, [320.5293944425378], rtol=1e-9)


def test_isa_troposphere_supports_a_batch_of_altitudes() -> None:
    adapter = IsaTroposphere(IsaTroposphereConfig())
    altitude = np.array([0.0, 5000.0, 11000.0])
    state = adapter.state(altitude)
    np.testing.assert_allclose(state.ambient_temperature, [288.15, 255.65, 216.65])
    np.testing.assert_allclose(
        state.ambient_pressure,
        [101325.0, 54019.888188145786, 22632.040095007793],
        rtol=1e-9,
    )
    np.testing.assert_allclose(
        state.density,
        [1.225000018124288, 0.736115547399152, 0.3639176481016034],
        rtol=1e-9,
    )


def test_isa_troposphere_density_and_pressure_decrease_monotonically_with_altitude() -> None:
    adapter = IsaTroposphere(IsaTroposphereConfig())
    altitude = np.linspace(0.0, 11000.0, 50)
    state = adapter.state(altitude)
    assert np.all(np.diff(state.density) < 0.0)
    assert np.all(np.diff(state.ambient_pressure) < 0.0)
    assert np.all(np.diff(state.ambient_temperature) < 0.0)  # lapse rate is negative
