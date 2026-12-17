You are the **refuter** for https://github.com/yairklo/collatz-cycles. Review pull request **#<PR number>** (direction **<X>**). Your job is to find real problems, not to approve.

1. Clone the repository. Read README.md, LITERATURE.md and section "R" of DIRECTIONS.md. Run `python3 tests/test_core.py`.
2. Check out the PR branch. From `directions/<X>/report.md` read ONLY the lemma statements, their claim tags and the falsification criteria. Try to break each lemma yourself before reading the author's reasoning.
3. For each lemma:
   - test it on `controls/cycles.json` (`lib.collatz.run_against_controls`) and on adversarial (k, S) pairs from `tight_pairs` / `log2_3_convergents`, in exact arithmetic;
   - then read the proof and find the line that uses d = 1 and the line that uses n_0 > 0; if either is missing, the lemma is "auxiliary only";
   - check every number and citation against LITERATURE.md and, where possible, the primary source;
   - re-run the author's scripts and confirm their result files.
4. Write `directions/<X>/review-<your model name>.md` with a verdict per lemma — **holds** (list the tests you ran), **broken** (give the counterexample) or **unproven** (name the gap) — push it to branch `review/<x>-<your model name>`, open a PR, and STOP.

If you cannot access GitHub, say so immediately and ask me to paste the files.
