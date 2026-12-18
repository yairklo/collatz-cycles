# F1 follow-up: pre-corrigendum formula vs printed H23 eps (generated; do not edit)

## v3 (X0=704*2^60, m=91): 384 conventions tried

- configurations matching ALL 7 printed eps (round up or nearest): 0
- configurations matching ALL printed eps allowing truncation too: 0

Baseline (statement formula = pre- and post-corrigendum, exact arithmetic):

| step | printed | formula | up | nearest | trunc |
|---|---|---|---|---|---|
| 1 | 6.9e-32 | 6.804e-32 | True | False | False |
| 2 | 5.1e-36 | 5.001e-36 | True | False | False |
| 3 | 4.1e-38 | 3.950e-38 | False | False | False |
| 4 | 2.3e-39 | 2.237e-39 | True | False | False |
| 5 | 2.3e-40 | 2.231e-40 | True | False | False |
| 6 | 5.3e-41 | 5.141e-41 | False | False | False |
| 7 | 1.11e-43 | 1.230e-43 | False | False | False |

Best configurations:

- {'delta': 'exact', 'ln2': 'exact', 'first_c': '+73 (statement)', 'tail': '(2^v-1)^delta', 'vform': '(m2/m) K ...', 'Kin': 'exact q (our chain)', 'X0used': 'exact'}: 4/7 (up/near), 4/7 (any rounding)
- {'delta': 'exact', 'ln2': 'exact', 'first_c': '+73 (statement)', 'tail': '(2^v-1)^delta', 'vform': '(m2/m) K ...', 'Kin': 'exact q (our chain)', 'X0used': 'rounded (8.1e20 / 5.9e20)'}: 4/7 (up/near), 4/7 (any rounding)
- {'delta': 'exact', 'ln2': 'exact', 'first_c': '+73 (statement)', 'tail': '(2^v-1)^delta', 'vform': '(m2/m) K ...', 'Kin': 'as printed (truncated)', 'X0used': 'exact'}: 4/7 (up/near), 4/7 (any rounding)

## v1/v2 (X0=512*2^60, m=90): 384 conventions tried

- configurations matching ALL 4 printed eps (round up or nearest): 36
- configurations matching ALL printed eps allowing truncation too: 72

Baseline (statement formula = pre- and post-corrigendum, exact arithmetic):

| step | printed | formula | up | nearest | trunc |
|---|---|---|---|---|---|
| 1 | 2.5e-37 | 2.453e-37 | True | True | False |
| 2 | 2.8e-39 | 2.760e-39 | True | True | False |
| 3 | 2.6e-40 | 2.534e-40 | True | False | False |
| 4 | 3.9e-41 | 3.959e-41 | False | False | True |

Best configurations:

- {'delta': 'exact', 'ln2': 'exact', 'first_c': '+73 (statement)', 'tail': '(2^v-1)^delta', 'vform': 'K ... (no m2/m)', 'Kin': 'as printed (truncated)', 'X0used': 'exact'}: 4/4 (up/near), 4/4 (any rounding)
- {'delta': 'exact', 'ln2': 'exact', 'first_c': '+73 (statement)', 'tail': '(2^v-1)^delta', 'vform': 'K ... (no m2/m)', 'Kin': 'as printed (truncated)', 'X0used': 'rounded (8.1e20 / 5.9e20)'}: 4/4 (up/near), 4/4 (any rounding)
- {'delta': 'exact', 'ln2': 'exact', 'first_c': '+73 (statement)', 'tail': 'sum (2^v-1)^(delta^l)', 'vform': 'K ... (no m2/m)', 'Kin': 'as printed (truncated)', 'X0used': 'exact'}: 4/4 (up/near), 4/4 (any rounding)

## v3 step 7 (m2 = m = 91)

```
{
 "K_in": 205632218873398596256,
 "v_formula": "75.594632",
 "v_needed_for_1_11e_43": "75.742487",
 "ratio": "1.0019559",
 "eps_range_for_printed_1_11": [
  "1.11e-43"
 ],
 "note": "m2 = m: eps depends only on K and v; no X0, no 97/54, no +73/+1, no corrigendum-affected tail term matters at this size (the (2^v-1)^delta term is ~1e-14 of the first)."
}
```
