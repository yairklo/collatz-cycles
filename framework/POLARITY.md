# Problem polarity — instantiating the framework

The stage machine, the roles, the context discipline and `LESSONS.md` are polarity-independent. Two
things must be re-derived for every problem: **what the control set is** and **what the two filters
say**. Get these wrong and the whole apparatus runs without biting.

Work through this at Stage 0, write the answers into `PROBLEM.md` and `RULES.md`, and state the
polarity in `README.md` so no agent assumes the wrong one.

---

## A. Refutation — "no X exists"

*Collatz cycles; no solutions to a Diophantine equation; no graph with these parameters.*

- **Control set:** the nearest families where X *does* exist. Exhaustive, with every derived quantity
  precomputed.
- **Filter 1 (near-miss):** every lemma must name the line of its proof that fails on the controls.
  No such line → auxiliary tool, excludes nothing.
- **Filter 2 (over-generality):** an argument that would also settle a generalization known false,
  open, or undecidable is wrong.
- **Where errors hide:** in the step that discards the most candidates.
- **Verification is expensive** — the claim is universal, so a refuter with an independent
  reimplementation is mandatory before anything is believed.

## B. Construction — "find an X" / "find the largest n for which X is achievable"

*Collisions in a hash reduced to n rounds; a counterexample; a certificate, witness, or packing.*

This is the opposite polarity and it inverts most of the review burden.

- **A positive result is self-certifying.** Two messages and one hash call settle it. The refuter
  role shrinks to "run the verifier on a clean machine" — which must be a thirty-line
  dependency-free script, independent of the attack code, and written by someone else.
- **The review burden moves to the negative and probabilistic claims**, which is where the actual
  science is: "no differential path of weight ≤ w exists for these rounds", "this path holds with
  probability 2^−k", "the search space was covered". None of these is self-certifying, and all of
  them need a refuter, pre-registered criteria, and an independent recount.
- **Control set:** the published results at lower parameter values, plus their certificates. A new
  pipeline must **reproduce the known record before anyone believes its new one** — this is the
  calibration test of `PLAYBOOK.md` Stage 3, and here it is the whole ballgame.
- **Filter 1 becomes the generic-attack filter.** Run the attack unchanged against (i) the full,
  unreduced object and (ii) an idealized version — a random oracle, or the same construction with
  randomized constants. If it still succeeds, the pipeline is broken, because nothing structural may
  beat the generic bound. This is the exact analogue of the near-miss filter: an attack that cannot
  tell the structured case from the ideal one has found a bug, not a weakness.
- **Filter 2 becomes the free-lunch filter.** If the method would also work on an arbitrary member of
  the construction family, it has not used the structure, and the claim is wrong.
- **Where errors hide:** in the conventions. Round indexing, endianness, padding, the message
  schedule, whether the claim is a collision, a semi-free-start collision, or a free-start collision —
  these are not the same result, and conflating them is the most common way such a claim dies.
  `LESSONS.md` L9 applies with full force: compute both readings against a published test vector.
- **Budget is a first-class gate.** This polarity can consume GPU-hours or core-years where a
  refutation problem consumes minutes. The cheap falsification test before the expensive run stops
  being good hygiene and becomes the main control: every search gets a stated budget, a checkpointing
  scheme, and a pre-registered "stop and report" condition.
- **Scope.** Reduced-round cryptanalysis is ordinary published research. The same pipeline pointed at
  producing forgeries against a deployed system is a different activity and outside this framework.
  State in `PROBLEM.md` which one you are doing.

## C. Bound improvement — "push the record from n to n+1"

*The quantity most of these projects actually move, whichever polarity they sit in.*

- `LESSONS.md` **L1 is the whole game**: the record is the one number that dates fastest, and it is
  frequently held by a preprint or a formalization repository rather than a journal. Establish its
  current value, with the date checked, before briefing anyone. The cost of skipping this is the
  entire project.
- Ask early whether the bound can reach the real goal **in principle**. Compare the growth of the
  bound with the size of the space it has to cover. If the lower bound grows by a constant per paper
  and would have to grow proportionally to the problem size, the direction cannot close, however many
  increments it yields. That is worth knowing in Stage 2, not Stage 5.
- Identify what the bound is **chained to** — a verification limit, a search budget, an analytic
  constant — and ask whether a different method could break the chain. Breaking the chain is worth
  more than another increment, and is the only kind of result in this class that compounds.

---

## Instantiation checklist

1. Which polarity? Can it be restated in another, more tractable one?
2. What is the control set, concretely, and what script regenerates it?
3. What does Filter 1 say here — what must the method fail on?
4. What does Filter 2 say here — which generalization must it not settle?
5. What is the calibration test — which published value must the pipeline reproduce exactly?
6. Which conventions could silently differ, and which published test vector pins them down?
7. Which component will do the most work, and how will it be tested independently?
8. What is the budget per stage, and what is the stop condition?
