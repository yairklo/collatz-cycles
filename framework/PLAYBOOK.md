# Playbook — running agents on a mathematical problem

A stage machine with human gates. Each stage ends with a pull request and a stop. The owner
decides at every gate; agents never decide to continue.

Read `LESSONS.md` before using this. It is the empirical part — every rule there was paid for.

---

## Roles

| Role | Does | Must NOT be |
|---|---|---|
| **Manager** | frames the problem, builds stage 0, writes directions, reviews every PR, keeps the ledger | an author of the work it reviews |
| **Scout** | the literature brief, including the current value of every number the project aims to beat | reused for research work (its job is facts, not ideas) |
| **Worker** | one direction, one branch, one folder | told what the other workers are doing, beyond the ledger |
| **Refuter** | attacks one PR with its own independent reimplementation | the model that wrote that PR |
| **Formalizer** | machine-checked proofs of what survived | the one who decides whether something survived |

**Model assignment.** Put the strongest reasoning on the direction most likely to produce a real
result, and on the refuter. Use *different model families* for worker and refuter — a model tends
to reproduce its own blind spots, including its own arithmetic conventions.

---

## Stage 0 — Frame (manager only, no agents)

Nothing is delegated until this exists, because every agent's output is judged against it.

1. **`PROBLEM.md`** — the exact statement, the objects, the binding definitions, the target claim,
   and what would count as a real result versus a dead end. One page.
2. **The control set** — the single most valuable artifact. See `LESSONS.md` L3.
   Find the nearest families of instances where the thing you are trying to exclude **does
   happen**, enumerate them exhaustively, and store them as data with every derived quantity.
3. **The core library** — exact arithmetic (integers and rationals, never floats for a decision),
   enumerators (exhaustive, random, **adversarial**), and a `run_against_controls(claim)` function.
4. **Tests** — the control set verified by **two independent methods**, and every definition
   checked against actual instances (L9).

**Gate:** tests pass from a clean checkout with no external dependencies. The owner runs them once.

---

## Stage 1 — Scout (one fresh agent)

Produces `LITERATURE.md`: known results with exact statements and sources, the technique each uses,
what limits it, known dead ends, and known-but-not-accepted claims so nobody cites them.

**Mandatory and non-negotiable:** for every number the project aims to beat, the scout searches for
that number's *current* value, including preprints, formalization repositories and corrigenda, and
reports the date it checked. A knowledge cutoff is a guarantee of being out of date (L1).

Every number and citation is tagged `[VERIFIED: source]`, `[SECONDARY]` or `[UNVERIFIED]`.

**Gate:** the owner spot-checks three citations at random. If one is wrong, the brief goes back.

---

## Stage 2 — Directions (manager)

Three to five directions that are **different in method**, so they can run in parallel without
overlapping and so a shared mistake cannot sink all of them. For each:

- the idea in two or three sentences;
- the first lemma, precisely stated;
- **where the problem's specificity enters** — the exact line that fails for the near-miss controls;
- the pre-registered falsification test and its failure criterion;
- the realistic payoff, stated honestly;
- **the prior-art query to run before any proof** (L2).

**Gate:** the owner picks which directions run and on which models.

---

## Stage 3 — Work (parallel workers)

Each worker: its own branch `agent/<direction>-<model>`, its own folder `directions/<X>/`, and
nothing else. Changes to the shared library go in a separate small PR with tests.

Order inside the stage is fixed:

1. **Pre-register** the falsification criteria in `directions/<X>/falsification.md`, in **its own
   commit, before any code exists** (L4).
2. Numerics before proofs: exhaustive for small cases, random for large, and **adversarial for the
   cases where the thing nearly happens** — random instances are almost never near the boundary.
3. Only then, proofs.
4. Report with a claim tag on every statement: `[PROVED]`, `[VERIFIED NUMERICALLY up to K]`,
   `[HEURISTIC]`, `[CONJECTURE]`.

**Gate:** the manager reviews each PR and independently recomputes the backbone numbers — cheaply,
in its own code. It does not re-derive everything; it checks what the whole argument rests on.

---

## Stage 4 — Refute (a different model, per positive claim)

Any claim stronger than "this direction is a dead end" goes to a refuter, which receives **the
lemma statements and the pre-registered criteria, not the reasoning**, and attacks them before
reading the proofs.

The refuter's deliverables: an independent reimplementation with **no shared code and no external
dependencies**, a verdict per lemma (**holds** / **broken** with the counterexample / **unproven**
with the gap), and an answer to the audit question "does the repository let me confirm the author's
claims about what changed when?"

Point it first at **the component that discards the most** — that is usually the least tested (L7).

**Gate:** nothing enters the ledger as "survived" before a refuter has cleared it.

---

## Stage 5 — Formalize and write up

Only what survived stage 4. Machine-checked, no `sorry`, no `native_decide`, standard axioms only,
hypotheses as explicit parameters rather than axioms, and every certificate re-checked by the
kernel. Then, and only then, a write-up — with the prior-art positioning from stage 2.

---

## The two universal filters

Both generalize to any "X does not exist" problem. Put them in `RULES.md` for every project.

**1. The near-miss filter.** Find the closest family where X *does* exist. Every lemma must point
to the exact line of its proof that fails there. A lemma with no such line cannot exclude anything;
label it an auxiliary tool and move on. In this repository the family is 3n+d for d ≠ 1, and the
negative integers.

**2. The over-generality filter.** If the argument would also settle a generalization that is known
to be false, known to be open, or known to be **undecidable**, the argument is wrong. For Collatz,
Conway (1972) proved that the generalized problem with arbitrary rational multipliers per residue
class is undecidable, so any method that would work for every such variant is refuted before it is
read.

---

## Ledger discipline

`RESULTS.md` is the project's shared memory and the only thing workers read about each other.
The manager writes it, only on merge, one line per item, under four headings: **Baseline**,
**Survived**, **Killed** (with the reason, so nobody repeats it), **Inconclusive**.

A claim recorded as "pending review" stays pending until a refuter clears it. Supersession is
recorded too — a result the literature already has is moved out of **Survived** with a note, not
quietly deleted.
