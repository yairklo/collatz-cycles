# framework — running agents on a hard mathematical problem

A reusable method for handing a mathematical question to a team of AI agents and getting back
something you can trust. Built from, and paid for by, a real project: see `LESSONS.md`.

## Start a new problem

```bash
python3 framework/new_problem.py --name "Your problem" \
    --repo https://github.com/you/your-repo --dir ~/work/your-repo
```

Then work through `PLAYBOOK.md` from Stage 0. Send an agent one line:
`Clone <repo> and follow prompts/A.md exactly.` Everything it needs is in the repository.

## The files

| File | Read it when |
|---|---|
| `PLAYBOOK.md` | always, first — the stage machine, the roles, the gates, the two filters |
| `POLARITY.md` | at Stage 0 — how to instantiate the control set and the filters for *your* problem |
| `LESSONS.md` | always — the empirical rules; follow it over your own judgement, and append to it |
| `CONTEXT.md` | when assigning work — what each role reads, and what it must not |
| `prompts/` | ready-to-send prompts: manager, scout, worker, refuter, formalizer |
| `new_problem.py` | once per problem — scaffolds the repository, templates included |

## The method in one page

Agents are fast, confident, and wrong in ways that are expensive to discover late. Everything here
exists to make a wrong answer cheap to find:

- **Gates, not autonomy.** Every stage ends with a pull request and a stop. The owner decides.
- **A control set.** Instances where the thing you are chasing is already known to happen. Every
  claim is run against it mechanically. This is the highest-leverage artifact in the whole method.
- **Two filters.** A method that cannot distinguish your case from the control cases proves nothing;
  a method that would also settle a known-impossible generalization is wrong. `POLARITY.md` says
  what they mean for your problem.
- **Pre-registration.** Criteria in their own commit, before the code, including a calibration test
  that must reproduce a published value exactly.
- **An adversarial reviewer of a different model family**, given statements before reasoning, which
  reimplements the central computation with no shared code.
- **A ledger, not a conversation.** `RESULTS.md` is the only thing agents learn about each other.
- **Exact arithmetic, standard library only** in anything that verifies anything.
- **Negative results are deliverables**, and are recorded with their reasons.

## What this method is good at, and what it is not

It is good at keeping a fast, parallel, agent-driven investigation honest: catching arguments that
prove too much, numbers that cannot be reproduced, and results that are already in the literature.

It does not supply mathematical ideas. Where a problem's bottleneck is a missing idea, this method
will efficiently produce well-documented dead ends — which is worth something, and is not a proof.
Where the bottleneck is search over a well-defined space, it is worth a great deal more. Decide
which you are facing in Stage 2, and say so out loud.
