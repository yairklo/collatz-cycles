# Direction L, Stage 1 — falsification criterion

Written BEFORE any Lean proof was written or built (timestamp in the commit history: this file
is committed alone, before the Lean sources).

The Stage-1 formalization is FALSIFIED (reported as failed) if ANY of the following happens:

1. `lake build` in `directions/L/lean/` exits non-zero, or prints any `sorry` warning.
2. `grep -rn "sorry\|admit\|native_decide\|^axiom\|implemented_by\|@\[extern" directions/L/lean/CollatzCycles*`
   finds anything (no `sorry`, no new `axiom`, no `native_decide`, which would add the axiom
   `Lean.ofReduceBool`).
3. `#print axioms` of any main theorem lists anything other than a subset of
   `propext`, `Classical.choice`, `Quot.sound`.
4. For any of the 115 control cycles in `controls/cycles.json` (including all d ≠ 1) or the
   trivial-cycle repetitions in `trivial_repeats`, the generated Lean file
   `CollatzCycles/Controls.lean` fails to build, i.e.
   (a) the cycle cannot be packaged as a `Cycle d` (its step relations, oddness and closure are
       checked by `decide` in the kernel), or
   (b) the value of S or Σ computed by the Lean definitions differs from the value computed in
       Python by `lib/collatz.py`, or
   (c) the cycle-equation or product-identity theorem cannot be applied to it.
5. The d = 1 theorem (S ≤ 2k, 2^S > 3^k) can be applied to a cycle with d ≠ 1 or with n_0 ≤ 0
   (it must not: its hypotheses `d = 1` and `0 < n_0` must be genuinely used). Checked by
   exhibiting, in Lean, control cycles (d = −1 minimum 1; d = 5 minimum 1; d = 1 on the negative
   cycle through −1) for which the conclusion is FALSE (proved by `decide`).
6. The trivial cycle (n_0 = 1, k = 1, S = 2) does not satisfy the cycle equation by `decide`.

Python cross-check: `directions/L/gen_controls.py` writes the Lean control file from
`controls/cycles.json` using exact integers; its log goes to `directions/L/results/gen_controls.log`
and the build log to `directions/L/results/lake_build.log`.
