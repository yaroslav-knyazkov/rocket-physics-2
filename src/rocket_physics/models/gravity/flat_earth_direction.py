"""The `gravity_direction` test adapter (§4.2 Seam 3, §17): the flat-Earth direction model.
Direction is fixed once and for all, `e_gz` (gravity.tex line 65-69, \\S\\ref{model:gravity:
direction}) -- independent of position, and therefore of time. Same shape as `wind/zero.py`'s
`ZeroWindConfig`/`ZeroWind` (an empty config, a `position`/`t`-independent constant result).

`position`'s shape/frame is left deliberately unspecified by `protocols.py::GravityDirectionModel`
-- this adapter ignores the argument entirely, so it never has to pick a convention for it. The
fixed unit vector returned is in the project's NED ground frame (x=North, y=East, z=Down):
`(0.0, 0.0, 1.0)`, i.e. "down" is +z under NED. This is a judgment call with no real consumer yet
(§17: "M1 still only consumes magnitude"), not a frame fixed by any caller -- the first consumer
of `.direction` is free to reinterpret or replace it.

The vector flipped from `(0.0, 0.0, -1.0)` to `(0.0, 0.0, 1.0)` when the project's ground frame
convention switched from ENU (z-up) to NED (z-down): `\\hat g = \\hat e_{gz}` (gravity.tex lines
65-69) did not change -- it is still "points down" -- only the Cartesian representation of "down"
flipped sign, because z's meaning flipped. See dev/docs/latex/rewrite-pending.md, the 2026-12-08
"ground frame renamed ENU -> NED" entry, for the rationale.
Docs: dev/docs/latex/models/gravity.tex (§8.1, RP-007); no `Implements:` line (test double)."""

from __future__ import annotations

import numpy as np
import pydantic

_E_GZ_DOWN = np.array([0.0, 0.0, 1.0])


class FlatEarthDirectionConfig(pydantic.BaseModel):
    pass


class FlatEarthDirection:
    """Stateless (I4)."""

    def __init__(self, config: FlatEarthDirectionConfig) -> None:
        del config  # nothing to configure; kept for a uniform adapter constructor signature

    def direction(self, position: np.ndarray) -> np.ndarray:
        del position  # genuinely position-independent (gravity.tex line 65-69)
        return _E_GZ_DOWN
