"""`ControlSpec` (§5.1): `law` is a registry name (the escape hatch for a bespoke control law is
a named registry entry, not an inline lambda — §5.1's rules), `gains`/`actuator_limits` stay
plain JSON-safe mappings."""

from __future__ import annotations

import pydantic

from rocket_physics.config._base import ConfigModel
from rocket_physics.config.selection import SensorSelection


class ControlSpec(ConfigModel):
    law: str
    sample_rate_hz: float = pydantic.Field(gt=0.0)
    gains: dict[str, float] = {}
    actuator_limits: dict[str, float] = {}
    sensor: SensorSelection
