"""`Rocket` (§5.1): dry mass, geometry and the aerodynamics model selection — renamed from
`Vehicle` 2026-12-04, the user's own vocabulary, `architecture-stage2.md` §15/§22 D1.

`geometry` and `inertia_dry` stay plain `dict[str, float]` (§5.1's rules: JSON/TOML-safe, no
callables/arrays/paths) rather than their own nested models — the exact nose/body/fins
breakdown is indicative per §5.1 and not fixed by anything this ticket's tests require."""

from __future__ import annotations

import pydantic

from rocket_physics.config._base import ConfigModel
from rocket_physics.config.selection import AeroSelection


class Rocket(ConfigModel):
    dry_mass: float = pydantic.Field(gt=0.0)
    reference_area: float = pydantic.Field(gt=0.0)
    reference_diameter: float = pydantic.Field(gt=0.0)
    length: float = pydantic.Field(gt=0.0)
    cg_dry: float = pydantic.Field(ge=0.0)
    inertia_dry: dict[str, float] = {}
    geometry: dict[str, float] = {}
    aero: AeroSelection
