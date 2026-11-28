"""The single source of `CURRENT_SCHEMA_VERSION` (§5.1): every `Scenario` carries this value, and
a result's `provenance.schema_version` records which version produced it — a stale golden file
built against an older schema fails loudly instead of silently comparing apples to pears."""

CURRENT_SCHEMA_VERSION = 1
