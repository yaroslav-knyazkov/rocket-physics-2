"""`Dispersion` (§5.1): per-field distributions for Monte Carlo, §5.1's own example —
`{"vehicle.dry_mass": {"normal": [m, sigma]}}`. `fields` maps a dotted config field path to a
`{distribution_name: params}` mapping; the distribution names/param shapes are the noise-model
registry's concern (`models/noise.py`), not validated strictly here."""

from __future__ import annotations

from rocket_physics.config._base import ConfigModel


class Dispersion(ConfigModel):
    fields: dict[str, dict[str, list[float]]] = {}
