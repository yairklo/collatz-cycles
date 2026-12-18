# Lessons

Rules paid for by actual failures. Each entry: the rule, what it cost, and what to do.
**Append to this file whenever a stage goes wrong. It is the most valuable file in the framework.**

Origin of L1–L12: the Collatz m-cycle project, 2026-12-17/18 — four directions, five agent PRs,
one superseded result.

---

### L1 — Look up the current value of any number you intend to beat, before briefing anyone
**Cost: the entire main direction.** The brief named the published record as the state of the art
and four agents were briefed on it. The record had in fact moved several times that year, after the
manager's knowledge cutoff, and the stage-0 searches had not surfaced it: a peer-reviewed paper and
a kernel-checked formalization were both already far ahead, and the formalization used essentially
the same method the agent then reinvented. The agent's result was correct and superseded on the day
it was produced.
**Do:** before stage 1 closes, search explicitly for the target number's current value — preprints,
formalization repositories, corrigenda, and the "who cites this" trail. Record the date checked. A
knowledge cutoff is not a risk of being out of date; it is a guarantee.

### L2 — Prior art is checked per direction, not per project
**Cost: a lemma's novelty claim.** A direction proved a clean lemma about a restricted family. A
single search afterwards found a preprint studying exactly that family and asserting the same
phenomenon by example. The lemma's rigorous core was still new; the framing was not.
**Do:** every direction carries a prior-art query in its definition, run before the proof is
written, not after.

### L3 — The near-miss control set is the highest-leverage thing you can build
**Value: it is what made every review possible.** Instances where the phenomenon *does* occur turn
"is this argument sound?" into a mechanical check. It caught a plausible lemma within seconds, and
it let a refuter confirm a search's correctness by feeding real cycles back into the d-generic code
and checking they were returned rather than excluded.
**Do:** build it in stage 0, exhaustively, with every derived quantity precomputed, and never
hand-edit it — regenerate it.

### L4 — Pre-register the falsification criterion in its own commit, before the code
**Value: it is the only thing that makes "the test passed" mean anything.** One agent did this and
its later report could be audited. When its calibration test failed twice and it repaired the
harness, the pre-registration is what let a reviewer ask the right question.
**Do:** criteria commit first, code second. Enforce it; it costs nothing.

### L5 — Verification means a different model reimplementing from scratch
**Value: it found a real defect and it resolved a dependency problem in one move.** The refuter
wrote its own certified interval arithmetic in the standard library, shared no code, and reproduced
a 75,943-candidate search exactly — then found a floor-vs-round defect on values above 2^53 that
happened to be harmless here and would not have been next time.
**Do:** refuter ≠ author's model. No shared code. Statements first, reasoning afterwards.

### L6 — Nothing in the verification path may depend on an external package
**Cost: the manager could not re-run the main result.** The agent's pipeline needed a third-party
numerics library that was not installed and could not be installed in the reviewing environment.
**Do:** exact integers, rationals and the standard library's arbitrary-precision decimals only. A
result nobody else can run is not a result.

### L7 — Test the component that does the most work
**Cost: nearly a false clear.** In the main result, one bound discarded 74,842 of 75,943 candidates
— and it was the one component the agent's own calibration test explicitly did not cover. The
agent said so honestly in its report, which is the only reason it was caught.
**Do:** ask of every argument, "which step eliminates the most?" and point the refuter there first.
Ask also whether the cross-check is really independent, or shares that component.

### L8 — One commit for everything destroys auditability
**Cost: an unanswerable question.** An agent reported that it had fixed only its test harness and
not its search code between runs. All code and results had landed in a single commit, so the claim
could not be checked from the repository at all. It was probably true; it was unverifiable.
**Do:** require commits that separate criteria, code, and results.

### L9 — Check definitions against instances, not against the literature's prose
**Cost: a wrong definition sat in the rules file and was briefed to four agents.** The project's own
`README` glossed the central parameter as "the number of local minima", following the literature's
informal description. Checked against the control set, that count differs from the correct one (the
number of blocks) on 85 of 115 instances. The code had been right all along; only the stated
definition was wrong — which is worse, because that is what agents read.
**Do:** for every definition, compute both readings on the control set and confirm they agree. If
they do not, the gloss is wrong, whoever wrote it.

### L10 — Say up front that a negative result is a deliverable
**Value: three of four directions returned honest negatives.** Agents that are not told this
manufacture positives. Agents that are told it produce the most useful output of the project: a map
of where the wall is.
**Do:** put "this direction is probably a dead end" in the rules as a legitimate answer, and record
killed ideas in the ledger with their reasons.

### L11 — A result that arrives easily is a bug until proven otherwise
**Value: a standing instruction that worked.** "If your argument appears to settle the whole
problem, it is almost certainly a bug — run the control set and find the error before reporting."
**Do:** keep it in the rules verbatim, and add the over-generality filter beside it: an argument
that would also settle a known-undecidable generalization is refuted before it is read.

### L12 — Agents read the ledger, not each other
**Value: no groupthink across four parallel directions.** Workers never talked to each other. The
shared memory was a manager-written ledger of survived and killed items. Two directions
independently hit the same barrier, which was information; had they been conferring, it would have
been a consensus.
**Do:** no inter-agent discussion. One ledger, written by the manager, read at the start of every
stage.

---

### How to add a lesson
One heading, the rule as an imperative, the cost or value in bold, what happened in two or three
sentences, and a **Do:** line. Write it the day it happens, while the evidence is still in the
pull request.
