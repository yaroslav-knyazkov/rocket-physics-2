"""LaTeX <-> code label checker (§8.4, RP-007).

`tests/test_model_docs.py` imports this module and asserts on it, the same split
`tools/layers.py` / `tests/test_layering.py` use. Three assertions, both directions, per §8.4:

1. Every `Implements:` label in `src/` resolves to a real `\\label{}` in `dev/docs/latex/`.
   Failure = code cites physics that was never written down.
2. Every `eq:*` label in `dev/docs/latex/` not marked `\\simtodo` or `\\notsim` has at least one
   `Implements:` reference. Failure = the paper claims something the simulator does not do.

   Both markers exempt a label, because both state the fact this assertion is about -- that the
   equation is not in the simulator. `preamble.tex` tells them apart by what is *owed*, not by
   what is true of the code: `\\simtodo` is a todo on the paper, `\\notsim` a plain statement of
   implementation status. An equation marked `\\notsim{not coded}` is as honestly unimplemented
   as one marked `\\simtodo`, so demanding an `Implements:` line for it would demand that `src/`
   cite code which, by that marker's own claim, does not exist.
3. Every directory under `models/` has a matching `dev/docs/latex/models/*.tex`, and vice versa --
   except a `.tex` page marked `\\reservedfamily{...}` (preamble.tex), which declares a reserved
   name for later work with no code package expected at all (e.g. actuation/sensors as of the
   2026-12 decision to delete their empty placeholder packages). Only the docs -> code direction
   is exempted this way: a real `models/<family>/` package still needs its own `.tex` page.

`docs_root` throughout this module is the LaTeX tree, `dev/docs/latex/` (the paper moved there
from a top-level `docs/` by user decision 2026-12-01; `tests/test_model_docs.py` pins the path).

Scope note (§8.4): label-level, not semantic. It cannot verify that the code computes the
equation it cites -- that is `tests/analytic/` and `tests/properties/`'s job.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# `Implements: eq:<family>:<name>` -- the exact docstring line shape §8.3 specifies.
_IMPLEMENTS_RE = re.compile(r"Implements:\s*(eq:[\w-]+:[\w-]+)")

# `\label{<name>}` -- matches both `model:<family>` and `eq:<family>:<name>` labels; callers
# filter by prefix as needed.
_LABEL_RE = re.compile(r"\\label\{([^}]+)\}")

_SIMTODO_RE = re.compile(r"\\simtodo\{")

# `\notsim{...}` -- the implementation-status marker (preamble.tex). Exempts a label from
# assertion 2 on the same grounds `\simtodo` does; see the module docstring.
_NOTSIM_RE = re.compile(r"\\notsim\{")

# `\reservedfamily{...}` -- preamble.tex's family-level counterpart to `\notsim`: a whole
# `dev/docs/latex/models/<family>.tex` page carries no code package at all, by design (a reserved
# name for later work, e.g. actuation/sensors as of the 2026-12 decision to delete their empty
# placeholder packages). Exempts that file from assertion 3's docs -> code direction below, the
# same way `\simtodo`/`\notsim` exempt an eq-label from assertion 2 -- a file-level marker rather
# than a label-level one, because assertion 3 compares whole files to whole directories, not
# individual labels.
_RESERVEDFAMILY_RE = re.compile(r"\\reservedfamily\{")


def implements_labels_in_src(src_root: Path) -> dict[str, Path]:
    """Every `Implements: eq:...` docstring reference under `src_root`, mapped to the file that
    carries it. A label referenced from two files keeps whichever file `rglob` visits last --
    not expected to happen in practice (each equation has one implementing function)."""
    labels: dict[str, Path] = {}
    for path in sorted(src_root.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        for match in _IMPLEMENTS_RE.finditer(text):
            labels[match.group(1)] = path
    return labels


def eq_labels_in_docs(docs_root: Path) -> dict[str, Path]:
    """Every `\\label{eq:...}` under `docs_root`, mapped to the `.tex` file declaring it."""
    labels: dict[str, Path] = {}
    for path in sorted(docs_root.rglob("*.tex")):
        text = path.read_text(encoding="utf-8")
        for match in _LABEL_RE.finditer(text):
            name = match.group(1)
            if name.startswith("eq:"):
                labels[name] = path
    return labels


def _eq_labels_marked_by(docs_root: Path, marker: re.Pattern[str]) -> set[str]:
    """`eq:*` labels whose own span of text contains `marker`.

    The checker is label-level (module docstring), so "marked" is positional, not semantic: a
    label's span runs from its `\\label{}` call to the *next* `\\label{}` call of any kind in the
    same file (or end of file, if it is the last label) -- the stretch of text that label "owns"
    before another label starts owning it. Shared by every marker predicate below so they cannot
    drift apart on what a label owns."""
    marked: set[str] = set()
    for path in sorted(docs_root.rglob("*.tex")):
        text = path.read_text(encoding="utf-8")
        positions = [(m.group(1), m.start()) for m in _LABEL_RE.finditer(text)]
        for i, (name, start) in enumerate(positions):
            if not name.startswith("eq:"):
                continue
            end = positions[i + 1][1] if i + 1 < len(positions) else len(text)
            if marker.search(text[start:end]):
                marked.add(name)
    return marked


def simtodo_marked_eq_labels(docs_root: Path) -> set[str]:
    """`eq:*` labels marked `\\simtodo` (§8.2: "derived but deliberately not implemented")."""
    return _eq_labels_marked_by(docs_root, _SIMTODO_RE)


def notsim_marked_eq_labels(docs_root: Path) -> set[str]:
    """`eq:*` labels marked `\\notsim` (preamble.tex: "not in the simulator as it stands")."""
    return _eq_labels_marked_by(docs_root, _NOTSIM_RE)


def exempt_eq_labels(docs_root: Path) -> set[str]:
    """`eq:*` labels assertion 2 does not require an `Implements:` reference for: those carrying
    either unimplemented-status marker. Union rather than one combined regex so each marker stays
    separately inspectable by a caller that cares which one is present."""
    return simtodo_marked_eq_labels(docs_root) | notsim_marked_eq_labels(docs_root)


def model_family_dirs_in_src(models_root: Path) -> set[str]:
    """Family package names directly under `models_root`: a subdirectory with its own
    `__init__.py`. Naturally excludes sibling flat modules (`registry.py`, `protocols.py`,
    `noise.py`) and `__pycache__` (no `__init__.py`), without special-casing either."""
    return {
        entry.name
        for entry in models_root.iterdir()
        if entry.is_dir() and (entry / "__init__.py").is_file()
    }


def model_family_docs_in_tex(docs_models_root: Path) -> set[str]:
    """Family names implied by `dev/docs/latex/models/<family>.tex` file stems."""
    return {path.stem for path in docs_models_root.glob("*.tex")}


def reserved_families_in_docs(docs_models_root: Path) -> set[str]:
    """Family names whose `dev/docs/latex/models/<family>.tex` page carries `\\reservedfamily{`
    anywhere in the file: a reserved name for later work with no code package expected at all, so
    assertion 3's docs -> code direction (`families_missing_code`) does not flag it. File-level,
    not label-level -- unlike `_eq_labels_marked_by`, there is no `\\label{}` to scope a span to,
    since the marker is about the whole page, not one equation in it."""
    reserved: set[str] = set()
    for path in sorted(docs_models_root.glob("*.tex")):
        if _RESERVEDFAMILY_RE.search(path.read_text(encoding="utf-8")):
            reserved.add(path.stem)
    return reserved


@dataclass(frozen=True)
class ModelDocsReport:
    """§8.4's three assertions, each surfaced as a sorted tuple of offending labels/names so a
    failing `assert report == ModelDocsReport(...)` or `assert report.is_clean()` prints a
    readable diff instead of a bare boolean."""

    missing_doc_labels: tuple[str, ...]
    """`Implements:` labels in `src/` with no matching `\\label{}` in the paper (assertion 1)."""

    undocumented_eq_labels: tuple[str, ...]
    """`eq:*` labels in the paper carrying neither unimplemented-status marker (`\\simtodo`,
    `\\notsim`) and with no `Implements:` reference (assertion 2)."""

    families_missing_docs: tuple[str, ...]
    """`models/<family>/` packages under `src/` with no `dev/docs/latex/models/<family>.tex`
    (assertion 3, code -> docs direction)."""

    families_missing_code: tuple[str, ...]
    """`dev/docs/latex/models/<family>.tex` files with no matching `models/<family>/` package
    under `src/` (assertion 3, docs -> code direction), excluding files marked `\\reservedfamily`
    (`reserved_families_in_docs`) -- a reserved name for later work is not a missing package."""

    def is_clean(self) -> bool:
        return not (
            self.missing_doc_labels
            or self.undocumented_eq_labels
            or self.families_missing_docs
            or self.families_missing_code
        )


def check_model_docs(*, src_root: Path, docs_root: Path) -> ModelDocsReport:
    """Run all three §8.4 assertions. `src_root` is `src/rocket_physics/`; `docs_root` is
    `dev/docs/latex/`."""
    implements = implements_labels_in_src(src_root)
    eq_labels = eq_labels_in_docs(docs_root)
    exempt = exempt_eq_labels(docs_root)

    missing_doc_labels = tuple(sorted(set(implements) - set(eq_labels)))
    undocumented_eq_labels = tuple(
        sorted(name for name in eq_labels if name not in exempt and name not in implements)
    )

    code_families = model_family_dirs_in_src(src_root / "models")
    doc_families = model_family_docs_in_tex(docs_root / "models")
    reserved_families = reserved_families_in_docs(docs_root / "models")
    families_missing_docs = tuple(sorted(code_families - doc_families))
    families_missing_code = tuple(sorted(doc_families - code_families - reserved_families))

    return ModelDocsReport(
        missing_doc_labels=missing_doc_labels,
        undocumented_eq_labels=undocumented_eq_labels,
        families_missing_docs=families_missing_docs,
        families_missing_code=families_missing_code,
    )
