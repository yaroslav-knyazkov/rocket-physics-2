"""config/selection.py: ModelSelection — "names-only, resolved later against the model
registry" (RP-004's own text). Validation against real registered names is context-driven
(pydantic v2's `context=`) precisely so config/ (L0) never has to import models/ (L1, §4.1).
"""

import pytest

from rocket_physics.config.selection import (
    AeroSelection,
    AtmosphereSelection,
    GravitySelection,
    ModelSelection,
    SensorSelection,
    WindSelection,
)


def test_a_name_is_accepted_when_no_known_names_context_is_supplied() -> None:
    # "Resolved later" — without a registry to check against, any name is syntactically valid.
    selection = ModelSelection.model_validate({"family": "atmosphere", "name": "isa"})
    assert selection.name == "isa"


def test_a_known_name_is_accepted_when_a_context_is_supplied() -> None:
    selection = ModelSelection.model_validate(
        {"family": "atmosphere", "name": "isa"},
        context={"known_names": {"atmosphere": {"isa", "constant"}}},
    )
    assert selection.name == "isa"


def test_an_unknown_name_fails_at_validation_time_when_a_context_is_supplied() -> None:
    with pytest.raises(Exception, match="unknown"):
        ModelSelection.model_validate(
            {"family": "atmosphere", "name": "bogus"},
            context={"known_names": {"atmosphere": {"isa", "constant"}}},
        )


def test_an_unknown_name_in_a_different_family_does_not_affect_this_one() -> None:
    # The context is keyed per family — only this selection's own family's known-name set
    # applies, even if other families are present in the same context.
    selection = ModelSelection.model_validate(
        {"family": "wind", "name": "zero"},
        context={"known_names": {"atmosphere": {"isa"}}},  # "wind" absent -> unchecked
    )
    assert selection.name == "zero"


@pytest.mark.parametrize(
    ("cls", "expected_family"),
    [
        (AtmosphereSelection, "atmosphere"),
        (WindSelection, "wind"),
        (GravitySelection, "gravity"),
        (AeroSelection, "aerodynamics"),
        (SensorSelection, "sensors"),
    ],
)
def test_family_preset_subclasses_fix_their_own_family(cls: type, expected_family: str) -> None:
    selection = cls.model_validate({"name": "whatever"})
    assert selection.family == expected_family
    assert isinstance(selection, ModelSelection)


def test_params_default_to_an_empty_dict_and_round_trip() -> None:
    selection = ModelSelection.model_validate({"family": "thrust", "name": "constant"})
    assert selection.params == {}
    round_tripped = ModelSelection.model_validate(selection.model_dump())
    assert round_tripped == selection
