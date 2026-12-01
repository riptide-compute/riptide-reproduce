# Expected results (`./run.sh small`: 200,000 trades)

AWS Graviton3 and Intel Xeon Sapphire Rapids, Python 3.12, pandas 2.3.3, polars 1.35.2, SciPy 1.16.3, Raya SDK 0.4.0.

**Exact (must match on every machine, in Python and in Raya):**

| Value | Expected |
|---|---|
| `trades_sha` | `88e3a6fc557a93c6` |
| `W100_exact_sums_sha` / `W1000_exact_sums_sha` | `f31fcf267f1c83d5` / `dbe4b0d5a19cf86c` |
| `leadlag_exact_sha` | `bce2273ceeaecfc0` |
| `raya run tick.ray` | `rolling_checksum 101094496439383050`, `leadlag_checksum 18190313995` (= `raya_compare_*`) |

**Float64 rolling variance, share of 20,000 windows not correctly rounded:**

| Method | 100 trades | 1,000 trades (Graviton3 / Xeon) |
|---|---|---|
| pandas, absolute prices | 100% | 100% |
| pandas, reference-relative | 100% | 99.955% / 99.945% |
| polars, absolute | 100% | 100% |
| polars, reference-relative | 100% | 99.95% |
| two-pass per window | 99.995% | 100% |

SciPy's float64 FFT lead–lag products: exact before rounding on 59.8% of lags on Graviton3 and 58.2% on Xeon (the
float path differs between the two CPUs); after rounding to integers, 100% at this size.
`errors.csv` has every sampled window (value, exact, relative error) and every lag.
