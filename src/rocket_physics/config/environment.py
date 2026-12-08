"""`Environment` (§5.1): `atmosphere` (ISA | table | constant) and `wind` (zero | power-law |
profile table) are each a names-only `ModelSelection`, resolved later against the model registry
(`config/selection.py`). `gravity` (constant | inverse-square | WGS84 magnitude, paired with a
flat-Earth | radial | ellipsoidal direction) is a nested composite of two such selections,
`GravitySelection = {magnitude, direction}` (§17, D2 option A) — composability the other two
families don't need yet."""

from __future__ import annotations

from rocket_physics.config._base import ConfigModel
from rocket_physics.config.selection import AtmosphereSelection, GravitySelection, WindSelection


class Environment(ConfigModel):
    atmosphere: AtmosphereSelection
    wind: WindSelection
    gravity: GravitySelection
