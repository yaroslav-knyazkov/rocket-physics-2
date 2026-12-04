"""dynamics/rhs_6dof.py: `make_6dof_rhs` -- M3 stub (§16). DEFERRED per architecture-stage1.md
§9 D7: no equations of motion exist yet, so this module is an unconditional raise, never
partial physics. Seam under test: calling `make_6dof_rhs(layout)`.
"""

from __future__ import annotations

import pytest

from rocket_physics.dynamics.rhs_6dof import make_6dof_rhs
from rocket_physics.errors import ModelError
from rocket_physics.types.state import point_state, sixdof_state


def test_raises_model_error_unconditionally_for_a_6dof_layout() -> None:
    with pytest.raises(ModelError):
        make_6dof_rhs(sixdof_state())


def test_raises_a_different_model_error_for_the_wrong_layout_kind() -> None:
    with pytest.raises(ModelError) as wrong_kind:
        make_6dof_rhs(point_state(d=1))

    with pytest.raises(ModelError) as not_implemented:
        make_6dof_rhs(sixdof_state())

    assert str(wrong_kind.value) != str(not_implemented.value)
