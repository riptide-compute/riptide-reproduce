# Expected results (`./run.sh small`: 1,024² image, 65,536-sample signals)

AWS Graviton3 and Intel Xeon Sapphire Rapids, NumPy 2.2.6, OpenCV 4.12, SciPy 1.16.3.

| Case | Exact result hash (every machine) | Float path returning the exact integer |
|---|---|---|
| int8 integer Gaussian 3×3 | `5d9225083b5443d9` | OpenCV float32: 100% of pixels |
| 7×7 | `0c4f9e69af6f62db` | 52.0% |
| 15×15 | `ce3964c30bc385d8` | 11.5% |
| 31×31 | `c43f714ba686547a` | 4.2% |
| 24-bit cross-correlation, 1,024 lags | `1707ab8a94f2d369` | SciPy FFT float64, rounded: 21.3% (Graviton3), 21.7% (Xeon) |

The FFT share differs between the two CPUs: the float path is not reproducible across machines; the exact one is.
`errors.csv` has 2,000 sampled pixels per kernel and every lag, with the value returned, the exact integer and the error.
