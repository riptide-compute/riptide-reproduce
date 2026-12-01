# Expected results (`./run.sh small`: 1,024 × 8,192 × 1,024)

AWS Graviton3 and Intel Xeon Sapphire Rapids, Riptorch 0.4.0, stock PyTorch 2.15 (CPU).

**Must match on every machine (exact):**

| Data | Exact product hash | Riptorch 0.4.0 int8 matmul |
|---|---|---|
| non-negative int8 (0–127) | `2db76194caaf8618` | 0 wrong entries, same hash |
| signed int8 (−128–127) | `f96f57fea0ce608e` | 0 wrong entries, same hash |

**Stock PyTorch shortcuts, wrong entries of 1,048,576:**

| Data | Device | float32 | float16 | bfloat16 | `torch._int_mm` |
|---|---|---|---|---|---|
| non-negative | Graviton3 and Xeon CPUs | 1,035,337 (98.7%) | 1,048,576 (100%) | 1,048,569 (100%) | — |
| non-negative | NVIDIA A10G | 668,615 (63.8%) | 1,048,576 | 1,048,569 | 0 (exact) |
| signed | all three | 0 | 1,036,336 | 1,045,785 | 0 on the A10G |

The float32 shortcut gives a different number of wrong entries on the GPU than on the CPUs for the same matrices.
PyTorch's own `torch._int_mm` (CUDA only) is exact here; Riptorch's int8 matmul is exact on every device.

With signed random data the sums stay inside float32's 2²⁴ exact range, so float32 is exact there; with non-negative
data (post-ReLU activations, positive weights) they do not. `errors.csv` has 4,096 sampled entries per method with
the value returned, the exact integer and the difference.
