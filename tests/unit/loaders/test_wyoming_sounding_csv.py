"""loaders/wyoming_sounding_csv.py: the L5 reader that turns the real sounding CSV shape into a
`WyomingSoundingAtmosphereConfig`. This is the one place file I/O and the raw hPa/Celsius/
(g/kg) column units are allowed to meet -- `models/atmosphere/wyoming_sounding.py` itself never
reads a file (Seam 4, `tests/test_layering.py`).

Fixture: `tests/data/wyoming_sounding_sample.csv`, a verbatim subsample (every 20th row, plus the
real final row) of the real balloon-telemetry CSV the user supplied -- real values, not
synthesized. The expected conversions below are the file's own first/last rows, hand-converted
independently of this loader (hPa*100, Celsius+273.15, (g/kg)/1000).
"""

from pathlib import Path

from rocket_physics.loaders.wyoming_sounding_csv import load_wyoming_sounding_csv

_FIXTURE = Path(__file__).resolve().parent.parent.parent / "data" / "wyoming_sounding_sample.csv"


def test_load_wyoming_sounding_csv_reads_every_data_row() -> None:
    # Fixture has 146 data rows (header + 146, confirmed by `wc -l` on the file: 147 lines).
    config = load_wyoming_sounding_csv(_FIXTURE)
    assert len(config.height_m) == 146
    assert len(config.pressure_pa) == 146
    assert len(config.temperature_k) == 146
    assert len(config.mixing_ratio) == 146


def test_load_wyoming_sounding_csv_converts_the_first_row_units_correctly() -> None:
    # Fixture's first data row: geopotential height_m=491, pressure_hPa=972.4, temperature_C=0.4,
    # mixing ratio_g/kg=3.72 -- hand-converted: 491 m (no change), 97240.0 Pa, 273.55 K,
    # 0.00372 kg/kg.
    config = load_wyoming_sounding_csv(_FIXTURE)
    assert config.height_m[0] == 491.0
    assert config.pressure_pa[0] == 97240.0
    assert abs(config.temperature_k[0] - 273.55) < 1e-9
    assert abs(config.mixing_ratio[0] - 0.00372) < 1e-12


def test_load_wyoming_sounding_csv_converts_the_last_row_units_correctly() -> None:
    # Fixture's real final row (the balloon's actual last logged fix): geopotential height_m=
    # 16078, pressure_hPa=100.0, temperature_C=-62.7, mixing ratio_g/kg=0.00 -- hand-converted:
    # 16078 m, 10000.0 Pa, 210.45 K, 0.0 kg/kg.
    config = load_wyoming_sounding_csv(_FIXTURE)
    assert config.height_m[-1] == 16078.0
    assert config.pressure_pa[-1] == 10000.0
    assert abs(config.temperature_k[-1] - 210.45) < 1e-9
    assert config.mixing_ratio[-1] == 0.0


def test_load_wyoming_sounding_csv_preserves_the_files_own_row_order() -> None:
    # The loader does not sort -- that is WyomingSoundingAtmosphere's own job on construction.
    # The real file ascends monotonically row by row (the balloon only goes up), so an unsorted
    # reader should already come out non-decreasing.
    config = load_wyoming_sounding_csv(_FIXTURE)
    heights = config.height_m
    assert all(heights[i] <= heights[i + 1] for i in range(len(heights) - 1))
