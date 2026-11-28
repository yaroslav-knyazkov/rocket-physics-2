"""SI conversion helpers — edge use only (§4.3 I5).

Units are SI everywhere inside the core; conversion happens only at the config and presentation
edges. No conversion function is defined yet: nothing in `config/` (RP-004), `loaders/` or
`presentation/` exists yet to need one. A function belongs here only once a real edge consumer
needs it — add it there, test-first, rather than pre-guessing the shape of a conversion no ticket
has specified (a consumer's actual input units are not yet known to this repo — I6: this module
must never name a specific consumer project either way).
"""
