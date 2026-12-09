"""L5 reader (`loaders/__init__.py`'s own rule: "the only readers of files in this package"):
parses a Wyoming-sounding-style balloon-telemetry CSV into a
`models.atmosphere.wyoming_sounding.WyomingSoundingAtmosphereConfig`, converting each column's
raw units to the model's canonical SI inputs. The model itself (L1) never opens a file --
Seam 4 bans `pathlib`/`os`/`sys`/network imports from L0-L4 outright (`tests/test_layering.py`)
-- so this reader is the only place that does.

Expected columns (architecture-stage3-ned.md §7, the real sample's own header): `geopotential
height_m` (-> `height_m`, already SI, no conversion), `pressure_hPa` (-> `pressure_pa`, x100),
`temperature_C` (-> `temperature_k`, +273.15), `mixing ratio_g/kg` (-> `mixing_ratio`, /1000).
Every other column (`time`/`longitude`/`latitude`/dew-point/ice-point/RH%/wind) is read by
`csv.DictReader` along with these four but never used -- not this family's concern.

Returns a value; does not pick a path or walk a directory (`loaders/__init__.py`'s own rule) --
the caller names the exact file."""

from __future__ import annotations

import csv
from pathlib import Path

from rocket_physics.models.atmosphere.wyoming_sounding import WyomingSoundingAtmosphereConfig

_HEIGHT_COLUMN = "geopotential height_m"
_PRESSURE_COLUMN = "pressure_hPa"
_TEMPERATURE_COLUMN = "temperature_C"
_MIXING_RATIO_COLUMN = "mixing ratio_g/kg"


def load_wyoming_sounding_csv(csv_path: str | Path) -> WyomingSoundingAtmosphereConfig:
    """Reads `csv_path` (the real sample's shape: header + per-row telemetry fix) and returns a
    `WyomingSoundingAtmosphereConfig` with every row's height/pressure/temperature/mixing-ratio
    converted to SI, in the file's own row order (the model sorts by height itself)."""
    height_m: list[float] = []
    pressure_pa: list[float] = []
    temperature_k: list[float] = []
    mixing_ratio: list[float] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            height_m.append(float(row[_HEIGHT_COLUMN]))
            pressure_pa.append(float(row[_PRESSURE_COLUMN]) * 100.0)
            temperature_k.append(float(row[_TEMPERATURE_COLUMN]) + 273.15)
            mixing_ratio.append(float(row[_MIXING_RATIO_COLUMN]) / 1000.0)

    return WyomingSoundingAtmosphereConfig(
        height_m=height_m,
        pressure_pa=pressure_pa,
        temperature_k=temperature_k,
        mixing_ratio=mixing_ratio,
    )
