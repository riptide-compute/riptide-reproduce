# Expected results (`./run.sh small`)

Measured 1 December 2026 from clean Ubuntu 24.04 boxes on AWS: Graviton3 (c7g.2xlarge, Arm) and Intel Xeon
Sapphire Rapids (c7i.2xlarge, x86), Python 3.12, NumPy 2.3.5, stock PyTorch 2.15 (CPU wheel), Riptorch 0.4.0.

**Must match on every machine (exact):**

| Value | Expected |
|---|---|
| `truth_sha` (float64 top-10 of the stored int8 vectors) | `05419af56697977e` |
| `riptorch_exact.sha` | `05419af56697977e` (equal to the truth: every query in the float64 order) |
| `riptorch_exact.queries_exact_order` | 64 of 64 |

**What stock PyTorch returned on these two CPUs (yours may differ, which is the point):**

| Method | Queries in the exact float64 order (of 64) | Same top-10 set |
|---|---|---|
| float32 | 62 | 63 |
| float16 | 29 | 57 |
| bfloat16 | 1 | 18 |

`errors.csv` lists every query: the top-10 each method returned, the float64 top-10, and how many of the 10 ranks differ.
