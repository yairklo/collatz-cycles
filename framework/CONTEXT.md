# Context discipline

An agent that reads everything reasons about nothing. Each role gets the minimum that makes its
judgement independent, and the repository — not the conversation — is the shared state.

## What each role reads

| Role | Reads | Deliberately does not read |
|---|---|---|
| **Scout** | `PROBLEM.md` | directions, prior results — they bias the search toward confirming them |
| **Worker** | `PROBLEM.md`, `RULES.md`, `LITERATURE.md`, `RESULTS.md`, its own section of `DIRECTIONS.md`, `lib/`, `controls/` | other directions' reports, other workers' branches, the owner's conversation with the manager |
| **Refuter** | `PROBLEM.md`, `RULES.md`, the target's **lemma statements and pre-registered criteria**, `lib/`, `controls/` | the target's proofs and reasoning — until after it has tried to break the statements itself |
| **Formalizer** | `PROBLEM.md`, the cleared statements, `lib/`, `controls/` | the exploratory history |
| **Manager** | everything | — |

## Rules

**The repository is the state.** Anything an agent needs must be a file in the repository. A fact
that exists only in a chat is lost at the next stage and cannot be audited. The corollary: a
one-line task message is the goal — `Clone <repo> and follow prompts/A.md exactly.`

**One agent, one folder, one branch.** `directions/<X>/` and `agent/<x>-<model>`. Nothing outside
it except a separate small PR against the shared library, with tests.

**The ledger is the only cross-channel.** `RESULTS.md`, written by the manager on merge. No agent
reads another's report during a stage. See L12.

**Statements before reasoning.** A refuter that reads the argument first inherits its framing, and
will check the steps instead of the claim.

**Re-brief, do not accumulate.** At each new stage an agent starts fresh from the files. Do not
carry a long transcript forward; carry `RESULTS.md`.

**Regenerate, do not quote.** Numbers live in generated data files with the script that produces
them. An agent that copies a number into prose creates a second source of truth that will drift.

**Keep the rules file short enough to be obeyed.** `RULES.md` is one page. If it grows past that,
the detail belongs in `PLAYBOOK.md` or `LESSONS.md`, which the manager reads and the workers do not.

## Sizing the fan-out

Parallel directions are cheap and independent; parallel agents on one direction are neither. Run
one worker per direction, and a refuter only on what claims a positive result. Two directions
reaching the same barrier independently is a finding; two agents conferring is a consensus.
