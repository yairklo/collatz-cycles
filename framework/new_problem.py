#!/usr/bin/env python3
"""Scaffold a new mathematical-investigation repository from this framework.

    python3 framework/new_problem.py --name "Beal small exponents" \
        --repo https://github.com/you/beal-small --dir ~/work/beal-small

Creates the stage-0 skeleton: PROBLEM.md, RULES.md, DIRECTIONS.md, RESULTS.md, LITERATURE.md,
lib/core.py, tests/, controls/, directions/, a copy of framework/, and prompts/ with the
placeholders filled in. Then follow framework/PLAYBOOK.md from Stage 0.

Nothing here is problem-specific: the manager fills PROBLEM.md and builds the control set.
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

PROBLEM = """# Problem

## Statement
<!-- The exact claim, in one or two sentences. What is being asserted or ruled out. -->

## Objects and binding definitions
<!-- Every symbol, defined once, here. Agents are briefed on this file; a wrong gloss here
     propagates to every direction (framework/LESSONS.md L9). For each definition, compute both
     plausible readings on the control set and confirm they agree before you write it down. -->

## The target claim
<!-- What we are trying to prove, and the quantity we are trying to move. -->

## Current record for that quantity
<!-- Value, source, and the DATE IT WAS CHECKED. Leave blank only until Stage 1 closes; a figure
     from memory is not a value (L1). -->

## What would count as a result
<!-- Be honest and specific. Also: what would count as a well-documented dead end. -->

## Near-miss families
<!-- The closest variants where the phenomenon DOES occur. These become controls/. -->

## Known over-general traps
<!-- Generalizations known to be false, open, or undecidable. Any argument that would also settle
     one of them is wrong. -->
"""

RULES = """# Rules (binding for every agent)

1. **No hand-waving.** Break every idea into small, precisely stated lemmas.
2. **The near-miss filter.** For every lemma, name the exact line of the proof that uses the
   problem's specific parameter, and the line that uses its sign or positivity constraint. Then run
   the lemma against `controls/`. A lemma with no such line holds in systems where the phenomenon
   occurs, so it cannot exclude anything: label it an auxiliary tool.
3. **The over-generality filter.** If the argument would also settle a generalization known to be
   false, open, or undecidable, it is wrong. See the traps listed in `PROBLEM.md`.
4. **Numerics before proofs.** Exact integers and rationals only; never decide a comparison in
   floating point. Standard library only — nothing in the verification path may need an external
   package. Three test families: exhaustive for small cases, random for large, and **adversarial**
   for cases near the boundary. Random instances are almost never near the boundary.
5. **Pre-register.** The falsification criterion, including a calibration test that reproduces a
   known value exactly, goes in its own commit before any code.
6. **Separate commits** for criteria, code, and results.
7. **Tag every claim:** `[PROVED]` / `[VERIFIED NUMERICALLY up to K]` / `[HEURISTIC]` /
   `[CONJECTURE]`. Cite only sources you are sure of; otherwise `[UNVERIFIED]`. Never invent a
   theorem name, year or number. Note a corrigendum beside every number taken from that paper.
8. **An easy result is a bug.** If your argument appears to settle the whole problem, run the
   control set and find the error before reporting it.
9. **A dead end is a deliverable.** "This direction fails, and here is precisely where the wall is"
   will be recorded as a result.
10. **One agent, one folder, one branch.** `directions/<X>/`, `agent/<x>-<model>`. Shared-library
    changes go in a separate small PR with tests. Tests may be added, never weakened. Never push to
    the main branch; open a pull request and stop at the end of your stage.
11. **Run your direction's prior-art query** before writing up any lemma as new.
"""

DIRECTIONS = """# Directions

Three to five directions, different in method. Owner picks which run, and on which models.

| ID | Direction | Character | Model |
|---|---|---|---|
| A |  |  |  |
| B |  |  |  |
| R | Refuter (reviews others' PRs) | adversarial, no own research | not the author's family |

---

## A — <title>

**Idea.** <two or three sentences>

**First lemma.** <precisely stated>

**Where the specificity enters.** <the line that uses the specific parameter; the line that uses
positivity or sign>

**Prior-art query.** <the exact search to run before writing this up as new>

**Stage-1 tasks.** <numbered, concrete>

**Falsification test, criterion fixed in advance.** <what result kills this direction; and the
calibration test that must reproduce a known value exactly before any new number is believed>

**Realistic payoff.** <honest>
"""

RESULTS = """# Results ledger

Written by the manager, only on merge. Every agent reads this at the start of every stage; it is
the only thing agents learn about each other. One line per item, with a link to the report.

## Baseline (Stage 0)

## Survived (passed the filters, the numerics, and a refuter)

_none yet_

## Killed (what failed and why — so nobody repeats it)

_none yet_

## Inconclusive

_none yet_

## Superseded (correct, but the literature was already ahead)

_none yet_
"""

LITERATURE = """# Literature brief

<!-- Written by the scout at Stage 1. Tag every number and citation [VERIFIED: source],
     [SECONDARY] or [UNVERIFIED]. -->

## Current records — checked <DATE>
<!-- For every quantity this project aims to beat: its value today, the sources searched
     (preprints, formalization repositories, corrigenda, citing papers), and the search terms. -->

## Known results

## Techniques and what limits them

## Known dead ends

## Claims that exist but are not accepted
<!-- Unrefereed preprints, retracted results, and any case where a claim failed because of a
     tooling or proof-checker bug rather than mathematics. List them so nobody cites them. -->

## Definitions as the literature uses them
"""

CORE = '''"""Core library. Exact arithmetic and the shared machinery every direction uses.

Standard library only. Nothing in the verification path may depend on an external package
(framework/LESSONS.md L6). For high precision use decimal.Decimal, not floats.
"""
from __future__ import annotations

import json
import os
import random
from decimal import Decimal, getcontext
from fractions import Fraction
from typing import Callable, Iterator, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
CONTROLS_PATH = os.path.join(HERE, "..", "controls", "controls.json")


# --------------------------------------------------------------- controls
def load_controls(path: str = CONTROLS_PATH) -> list[dict]:
    """The near-miss instances: cases where the phenomenon DOES occur."""
    with open(path) as f:
        return json.load(f)["controls"]


def run_against_controls(claim: Callable[[dict], bool],
                         controls: list[dict] | None = None) -> list[dict]:
    """claim(instance) returns True if the instance is CONSISTENT with your lemma.

    Returns the controls your lemma would wrongly exclude. An empty list is NOT evidence that a
    lemma is strong: a lemma whose proof never uses the problem's specific parameter accepts every
    control and still excludes nothing. Read framework/PLAYBOOK.md, "the two universal filters".
    """
    controls = controls if controls is not None else load_controls()
    return [c for c in controls if not claim(c)]


# --------------------------------------------------------------- precision
def precise(digits: int = 60):
    """Set Decimal precision with headroom. Never decide a comparison in float."""
    getcontext().prec = digits + 10


# --------------------------------------------------------------- enumerators
def exhaustive(size: int) -> Iterator:
    """Every instance of the given size. Replace with the problem's own enumeration."""
    raise NotImplementedError("define the problem's exhaustive enumeration")


def sampled(size: int, n: int, rng: random.Random) -> Iterator:
    """Random instances. Necessary but weak: random instances are almost never near the
    boundary, so almost any false inequality survives this test."""
    raise NotImplementedError("define the problem's random sampler")


def adversarial(limit: int) -> Iterator:
    """Instances where the phenomenon NEARLY occurs — the only numerical test that bites.

    For a problem governed by how well some irrational is approximated, these are the continued
    fraction convergents and semiconvergents. For a divisibility problem, the moduli where the
    obstruction nearly vanishes. Identify this for your problem in Stage 0; a direction that skips
    it has not been tested.
    """
    raise NotImplementedError("define the problem's adversarial cases")


def convergents(x: Decimal, terms: int = 40) -> list[tuple[int, int]]:
    """Continued-fraction convergents p/q -> x, exactly. Useful for adversarial cases."""
    cf, y = [], x
    for _ in range(terms):
        a = int(y)
        cf.append(a)
        frac = y - a
        if frac == 0:
            break
        y = 1 / frac
    out, p0, q0, p1, q1 = [], 1, 0, cf[0], 1
    out.append((p1, q1))
    for a in cf[1:]:
        p0, q0, p1, q1 = p1, q1, a * p1 + p0, a * q1 + q0
        out.append((p1, q1))
    return out


def semiconvergents(x: Decimal, terms: int = 40) -> list[tuple[int, int]]:
    """Convergents plus intermediate fractions — the best approximations with small denominators
    that convergents alone miss. Check these too before claiming a bound is tight."""
    cf, y = [], x
    for _ in range(terms):
        a = int(y)
        cf.append(a)
        frac = y - a
        if frac == 0:
            break
        y = 1 / frac
    conv, out = convergents(x, terms), []
    for i in range(1, len(conv) - 1):
        pm1, qm1 = conv[i - 1]
        pi, qi = conv[i]
        for t in range(1, cf[i + 1] + 1):
            out.append((pm1 + t * pi, qm1 + t * qi))
    return conv + out
'''

TESTS = '''"""Stage-0 sanity checks. Run: python3 -I tests/test_core.py

If any of these fail, the shared conventions are broken — fix that before any research.
The suite must pass from a clean checkout with no external packages installed.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.core import load_controls, run_against_controls  # noqa: E402

CONTROLS = load_controls()


def test_controls_present():
    """The control set is non-empty and every instance really is one."""
    assert CONTROLS, "no controls: build the near-miss set before doing anything else"
    # TODO: re-derive each control from its defining data, in exact arithmetic, and assert it
    # satisfies the problem's defining equation. Never trust the stored fields.


def test_controls_two_methods():
    """The control set must be reproduced by two INDEPENDENT methods (LESSONS.md L3)."""
    raise NotImplementedError("implement the second, independent derivation")


def test_definitions_agree_on_controls():
    """Every definition glossed from prose, computed both ways, must agree (LESSONS.md L9)."""
    raise NotImplementedError("compute both readings of each definition on the controls")


def test_control_runner():
    """A deliberately false claim must be caught; a trivially true one must exclude nothing."""
    assert run_against_controls(lambda c: False) == CONTROLS
    assert run_against_controls(lambda c: True) == []


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    todo, broken = [], []
    for t in tests:
        try:
            t()
            print("ok   ", t.__name__)
        except NotImplementedError as e:
            todo.append(t.__name__)
            print("TODO ", t.__name__, "-", e)
        except AssertionError as e:
            todo.append(t.__name__)
            print("TODO ", t.__name__, "-", e)
        except Exception as e:  # a real error, not unfinished scaffolding
            broken.append(t.__name__)
            print("FAIL ", t.__name__, "-", type(e).__name__, e)
    print(f"\\n{len(tests) - len(todo) - len(broken)}/{len(tests)} passing, "
          f"{len(todo)} still to implement, {len(broken)} failing; {len(CONTROLS)} controls")
    if todo or broken:
        print("Stage 0 is not complete. No research may be delegated until this suite passes.")
    sys.exit(1 if (todo or broken) else 0)
'''

CONTROLS_JSON = """{
 "description": "Near-miss instances: the closest families where the phenomenon DOES occur. Each entry is verified in exact arithmetic against the problem's defining equation. Regenerate with tools/build_controls.py; never hand-edit.",
 "search_bound": null,
 "controls": []
}
"""

README = """# __PROJECT__

An agent-run investigation of a mathematical problem, following `framework/PLAYBOOK.md`.

**Start here:** `PROBLEM.md` (what we are doing), `RULES.md` (binding for every agent),
`RESULTS.md` (what is known so far), `framework/PLAYBOOK.md` (the stage machine and the gates).

```bash
python3 -I tests/test_core.py     # must pass before any research
```

Standard library only. Nothing in the verification path may depend on an external package.

| Path | What | Who writes |
|---|---|---|
| `PROBLEM.md`, `RULES.md`, `DIRECTIONS.md`, `RESULTS.md` | the frame and the ledger | manager only |
| `LITERATURE.md` | verified literature brief | scout, then manager |
| `lib/`, `tests/` | shared exact-arithmetic library | PR with tests only |
| `controls/` | near-miss control set | regenerate, never hand-edit |
| `directions/<X>/` | one agent's work | that agent only |
| `prompts/` | ready-to-send agent prompts | manager only |
| `framework/` | the reusable method | copied in; update `LESSONS.md` as you learn |

Send an agent a single line: `Clone __REPO__ and follow prompts/A.md exactly.`
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--name", required=True, help="project name")
    ap.add_argument("--repo", required=True, help="repository URL agents will clone")
    ap.add_argument("--dir", required=True, help="directory to create")
    a = ap.parse_args()

    root = os.path.abspath(os.path.expanduser(a.dir))
    if os.path.exists(root) and os.listdir(root):
        sys.exit(f"{root} exists and is not empty")
    for d in ("lib", "tests", "controls", "directions", "prompts", "tools"):
        os.makedirs(os.path.join(root, d), exist_ok=True)

    def sub(text: str) -> str:
        return text.replace("__PROJECT__", a.name).replace("__REPO__", a.repo)

    files = {
        "README.md": sub(README), "PROBLEM.md": PROBLEM, "RULES.md": RULES,
        "DIRECTIONS.md": DIRECTIONS, "RESULTS.md": RESULTS, "LITERATURE.md": LITERATURE,
        "lib/core.py": CORE, "lib/__init__.py": "", "tests/test_core.py": TESTS,
        "controls/controls.json": CONTROLS_JSON,
        ".gitignore": "__pycache__/\n*.pyc\n", "directions/.gitkeep": "", "tools/.gitkeep": "",
    }
    for rel, content in files.items():
        with open(os.path.join(root, rel), "w") as f:
            f.write(content)

    shutil.copytree(HERE, os.path.join(root, "framework"),
                    ignore=shutil.ignore_patterns("__pycache__"))

    for rel in sorted(os.listdir(os.path.join(HERE, "prompts"))):
        with open(os.path.join(HERE, "prompts", rel)) as f:
            text = sub(f.read())
        with open(os.path.join(root, "prompts", rel), "w") as f:
            f.write(text)

    print(f"Created {root}\n\nNext (framework/PLAYBOOK.md Stage 0):\n"
          f"  1. Fill PROBLEM.md — definitions checked against instances, not prose.\n"
          f"  2. Build the near-miss control set and regenerate controls/controls.json.\n"
          f"  3. Implement lib/core.py's enumerators, above all `adversarial`.\n"
          f"  4. Make tests/test_core.py pass, including the second independent derivation.\n"
          f"  5. Establish the current value of every number you aim to beat, with today's date.\n"
          f"  Only then send prompts/scout.md.")


if __name__ == "__main__":
    main()
