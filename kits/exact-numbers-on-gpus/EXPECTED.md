# Expected results (`./run.sh small`: n = 1,024, 256 sampled entries)

| Machine | Correctly rounded float64 entries (of 256) |
|---|---|
| AWS Graviton3, NumPy / PyTorch CPU | 25 (largest error 372 ulps) |
| AWS Intel Xeon Sapphire Rapids, NumPy / PyTorch CPU | 26 (largest error 548 / 612 ulps) |
| AWS g5.xlarge host CPU (AMD EPYC), NumPy | 23 (largest error 560 ulps) |
| NVIDIA A10G, cuBLAS float64 (CUDA 12.8) | 19 (largest error 738 ulps) |
| same box, PyTorch CPU | 19 — bit-identical to cuBLAS on these entries, different from NumPy on the same CPU |

Exact rational reference hash (every machine): `c55c653db7408830`. `errors.csv` lists every sampled entry with the
value returned, the correctly rounded exact value and the error in ulps. The paper measured cuBLAS float64 correctly
rounded on 1–8% of sampled outputs on four data-centre GPUs.
