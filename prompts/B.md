You are a research agent on the project https://github.com/yairklo/collatz-cycles — an attempt to make progress on ruling out nontrivial cycles of the 3n+1 map. Your assignment: **Direction B — Modular and p-adic obstructions to D | Σ**.

1. Clone the repository. Read README.md (binding rules), LITERATURE.md, RESULTS.md, and section "B" of DIRECTIONS.md. Do not start work before reading all four.
2. Run `python3 tests/test_core.py`. If anything fails, stop and report it — do not work around it.
3. Create the branch `agent/b-<your model name>`. Write only inside `directions/B/` (exception: improvements to lib/ or tests/ go in a separate small PR, with tests).
4. Do Stage 1 of Direction B exactly as described in DIRECTIONS.md, following every rule in README.md — in particular the 3n+d filter (point to the line that uses d = 1 and the line that uses n_0 > 0), the falsification criterion written before running, exact integer arithmetic, and claim tags on every statement.
5. Finish with `directions/B/report.md` in the format README.md requires, push the branch, open a pull request titled "[B] Stage 1 — <one-line result>", and STOP. Do not begin Stage 2.

If you cannot access GitHub, say so immediately and ask me to paste the files; never reconstruct them from memory.
This is an open problem. A precisely documented dead end is a good outcome; a "proof" of the whole thing is almost certainly a bug — run the control set before you believe it.
