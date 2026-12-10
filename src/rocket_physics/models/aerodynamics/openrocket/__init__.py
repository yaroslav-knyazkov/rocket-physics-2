"""`models/aerodynamics/openrocket/` (RP-018+, OpenRocket-aerodynamics stage, §5.1): the new,
pure, un-registered L1 subpackage the stage's architecture doc lays out — nose/transition shape
profiles (`shapes.py`), the fixed-altitude flow reference (`flow.py`) and skin friction
(`friction.py`) so far; the rest of the drag build-up and normal-force build-up land in later
tickets of this same stage.

Public surface (§5.3): re-exports exactly the names each module "owns" (architecture §5.2), so
callers write `from rocket_physics.models.aerodynamics.openrocket import shapes` or import the
re-exported names directly from this package, never reach into a module's private helpers.
"""

from __future__ import annotations

from rocket_physics.models.aerodynamics.openrocket import shapes
from rocket_physics.models.aerodynamics.openrocket.flow import FlowReference
from rocket_physics.models.aerodynamics.openrocket.friction import (
    friction_cd,
    skin_friction_coefficient,
)
from rocket_physics.models.aerodynamics.openrocket.shapes import (
    enclosed_volume,
    planform_area,
    radius_at,
    wetted_area,
)

__all__ = [
    "shapes",
    "radius_at",
    "wetted_area",
    "enclosed_volume",
    "planform_area",
    "FlowReference",
    "skin_friction_coefficient",
    "friction_cd",
]
