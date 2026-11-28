"""config/schema_version.py: the single source of CURRENT_SCHEMA_VERSION. "Schemas carry a
schema_version: int. A result file records the schema version that produced it, so a stale
golden file fails loudly instead of silently comparing apples to pears." (§5.1)
"""

from rocket_physics.config.schema_version import CURRENT_SCHEMA_VERSION


def test_current_schema_version_is_a_positive_integer() -> None:
    assert isinstance(CURRENT_SCHEMA_VERSION, int)
    assert CURRENT_SCHEMA_VERSION >= 1
