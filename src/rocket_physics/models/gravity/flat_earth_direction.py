"""The `gravity_direction` test adapter (§4.2 Seam 3, §17): the flat-Earth direction model.
Direction is fixed once and for all, `-e_up` (gravity.tex line 65-69, \\S\\ref{model:gravity:
direction}) -- independent of position, and therefore of time. Same shape as `wind/zero.py`'s
`ZeroWindConfig`/`ZeroWind` (an empty config, a `position`/`t`-independent constant result).

`position`'s shape/frame is left deliberately unspecified by `protocols.py::GravityDirectionModel`
-- this adapter ignores the argument entirely, so it never has to pick a convention for it. The
fixed unit vector returned is a plain East-North-Up triple (`(0.0, 0.0, -1.0)`): a judgment call
with no real consumer yet (§17: "M1 still only consumes magnitude"), not a frame fixed by any
caller -- the first consumer of `.direction` is free to reinterpret or replace it.
Docs: dev/docs/latex/models/gravity.tex (§8.1, RP-007); no `Implements:` line (test double)."""

from __future__ import annotations

import numpy as np
import pydantic

_MINUS_E_UP = np.array([0.0, 0.0, -1.0])


class FlatEarthDirectionConfig(pydantic.BaseModel):
    pass


class FlatEarthDirection:
    """Stateless (I4)."""

    def __init__(self, config: FlatEarthDirectionConfig) -> None:
        del config  # nothing to configure; kept for a uniform adapter constructor signature

    def direction(self, position: np.ndarray) -> np.ndarray:
        del position  # genuinely position-independent (gravity.tex line 65-69)
        return _MINUS_E_UP
