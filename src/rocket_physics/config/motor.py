"""`Motor` (§5.1). `ThrustCurveSpec` implements §5.1's own worked example of the "no callables"
rule: a custom thrust curve is `{"kind": "samples", "t": [...], "F": [...]}`, resolved from a
`.eng`/`.rse` file by `loaders/` *before* the config is built — never a
`Callable[[float], float]` field. `"named"` is the other half of the same rule: a registry name
(resolved later, like `config/selection.py`'s `ModelSelection`) rather than an inline lambda."""

from __future__ import annotations

from typing import Literal

import pydantic

from rocket_physics.config._base import ConfigModel


class ThrustCurveSpec(ConfigModel):
    kind: Literal["samples", "named"]
    t: list[float] | None = None
    F: list[float] | None = None
    name: str | None = None
    params: dict[str, float | int | str | bool] = {}

    @pydantic.model_validator(mode="after")
    def _check_shape(self) -> ThrustCurveSpec:
        if self.kind == "samples":
            if self.t is None or self.F is None:
                raise ValueError('thrust_curve kind="samples" requires both t and F')
            if len(self.t) != len(self.F):
                raise ValueError(
                    f"thrust_curve t and F must be the same length "
                    f"(got {len(self.t)} and {len(self.F)})"
                )
        elif self.kind == "named" and self.name is None:
            raise ValueError('thrust_curve kind="named" requires a name')
        return self


class Motor(ConfigModel):
    propellant_mass: float = pydantic.Field(gt=0.0)
    burn_time: float = pydantic.Field(gt=0.0)
    thrust_curve: ThrustCurveSpec
    nozzle_exit_area: float = pydantic.Field(gt=0.0)
    cg_offset: float
    inertia_contribution: float = pydantic.Field(ge=0.0)
