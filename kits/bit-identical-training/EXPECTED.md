# Expected results (`./run.sh`)

Stock PyTorch 2.9.1 (CPU wheel), 200 steps, the same seed and data. The initial weights are identical everywhere;
the final weights are not:

| Machine | Threads | Final weights hash |
|---|---|---|
| AWS Graviton3 (c7g.2xlarge) | 8 | `4de086941dc430c1` |
| AWS Graviton3 | 1 | `1b95d1ed73186d35` |
| AWS Intel Xeon Sapphire Rapids (c7i.2xlarge) | 4 | `d4a9bd4e087427e4` |
| AWS Intel Xeon Sapphire Rapids | 1 | `70e02a97fb87feb5` |

Four runs, four different trained models. `compare.py` writes how many weights differ from the 1-thread CPU run and
by how much to `errors.csv`. Riptide's exact recipe gives one hash on every machine (paper 12); it ships in the next
Riptorch release.
