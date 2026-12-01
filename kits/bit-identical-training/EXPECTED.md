# Expected results (`./run.sh`)

Stock PyTorch 2.9.1 (CPU wheel), 200 steps, the same seed and data. The initial weights are identical everywhere
(`init_weights_sha` = `ac3785f34207f971`); the final weights are not:

| Machine | Threads | Final weights hash |
|---|---|---|
| AWS Graviton3 (c7g.2xlarge) | 8 | `4de086941dc430c1` |
| AWS Graviton3 | 1 | `1b95d1ed73186d35` |
| AWS Intel Xeon Sapphire Rapids (c7i.2xlarge) | 4 | `d4a9bd4e087427e4` |
| AWS Intel Xeon Sapphire Rapids | 1 | `70e02a97fb87feb5` |
| AWS g5.xlarge host CPU (AMD EPYC), PyTorch 2.9.1+cu128 | 2 | `f2349bf33c2535da` |
| same, 1 thread | 1 | `ed100b46f4d5be81` |
| NVIDIA A10G | — | `31278eae92198879` (373,689 weights differ from the 1-thread CPU run, by up to 7.5 × 10⁻⁶) |

Seven runs, seven different trained models: on Graviton3, 360,567 of the 400,394 weights differ between 8 threads and
1 thread (by up to 2.4 × 10⁻⁷); on the Xeon, 356,003 differ between 4 threads and 1. `compare.py` writes how many weights differ from the 1-thread CPU run and
by how much to `errors.csv`. Riptide's exact recipe gives one hash on every machine (paper 12); it ships in the next
Riptorch release.
