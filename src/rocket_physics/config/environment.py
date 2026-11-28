"""`Environment` (§5.1): `atmosphere` (ISA | table | constant), `wind` (zero | power-law |
profile table), `gravity` (constant | inverse-square | WGS84) — each a names-only
`ModelSelection`, resolved later against the model registry (`config/selection.py`)."""

from __future__ import annotations

from rocket_physics.config._base import ConfigModel
from rocket_physics.config.selection import AtmosphereSelection, GravitySelection, WindSelection


class Environment(ConfigModel):
    atmosphere: AtmosphereSelection
    wind: WindSelection
    gravity: GravitySelection
