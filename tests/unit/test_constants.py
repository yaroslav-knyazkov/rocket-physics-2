"""Physical constants (§7): each carries an Implements:/Docs: back-reference to
dev/docs/latex/appendix/constants.tex (§8.3) so RP-007's checker can later verify code <-> paper
agreement.

Seam: the constant's value — a known-good external literal (CGPM 1901 / ISO 80000-3), not
something this test re-derives the way the module would.
"""

from rocket_physics import constants


def test_standard_gravity_matches_the_cgpm_1901_defined_value() -> None:
    assert constants.STANDARD_GRAVITY_M_S2 == 9.80665
