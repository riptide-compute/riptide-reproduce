# Expected results (`./run.sh small`: 10,000 set-A loans + 2,000 set-B loans)

AWS Graviton3 and Intel Xeon Sapphire Rapids, Python 3.12, numpy-financial 1.0.0, Raya SDK 0.4.0. Identical on both.

**Exact (must match on every machine, in Python and in Raya):**

| Value | Expected |
|---|---|
| `exact_totals_sha` (total paid per loan, integer cents) | `f6fffabfa7d02c79` |
| `exact_apr_brackets_sha` (certified APR brackets) | `54e92195ed999c95` |
| Python `raya_compare` and `raya run schedule.ray` | `loans 12000  tie_loans_all_sets 2048  total_cents 857269863454  checksum 4926044202375516` |

**Effects (independent synthetic population; the paper's shares are in brackets):**

| Result | This kit | Paper |
|---|---|---|
| set-A loans with a half-cent-tie month | 1,825 (18.3%) | 16.6% |
| float64 schedule, same rounding rules, different total | 847 (8.5%), all of them tie loans | 7.2%, all tie loans |
| APR gap between the two permitted odd-period treatments | median 2.24 bp, max 17.45 bp | median 2.2 bp, max 19.1 bp |
| disclosed third decimal differs between the treatments | 9,640 of 10,000 (96.4%; 2 undecided) | 96.6% |
| spreadsheet PMT/RATE vs exact APR of its own convention | ≤ 0.009 bp | ≤ 0.021 bp |
| set B (may not disregard): spreadsheet outside the 1/8-point tolerance | 1,198 of 2,000 (59.9%), up to 55.1 bp | 50.5%, up to 55.2 bp |

`errors.csv`: per loan, the float64 schedule's total against the exact cents, the float64 Appendix J Newton APR and the
spreadsheet APR against the exact APR of the matching convention, in basis points. Arithmetic, not legal advice.
