"""config/_base.py: the shared `ConfigModel` base — "validation failures raise ConfigError
wrapping pydantic's message" (RP-004's own text), implemented once rather than per aggregate.
"""

import pytest

from rocket_physics.config._base import ConfigModel
from rocket_physics.errors import ConfigError


class _Example(ConfigModel):
    value: float


def test_validate_returns_an_instance_on_good_input() -> None:
    assert _Example.validate({"value": 1.0}).value == 1.0


def test_validate_wraps_a_pydantic_validation_error_as_config_error() -> None:
    with pytest.raises(ConfigError):
        _Example.validate({"value": "not a float"})


def test_validate_passes_context_through_to_field_and_model_validators() -> None:
    # Needed so config/selection.py's ModelSelection (also a ConfigModel) can still receive
    # `known_names` through the shared `.validate()` entry point.
    received = {}

    from pydantic import ValidationInfo, model_validator

    class _Observes(ConfigModel):
        value: float

        @model_validator(mode="after")
        def _see_context(self, info: ValidationInfo):
            received["context"] = info.context
            return self

    _Observes.validate({"value": 1.0}, context={"marker": True})
    assert received["context"] == {"marker": True}
