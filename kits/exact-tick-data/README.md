# Market data as small integers

Paper: [Exact tick data](https://riptidecompute.com/whitepapers/exact-tick-data).

**What you'll see.** 200,000 seeded synthetic trades (prices in ticks of 0.01, sizes in lots) and two independent
arrival streams of counts per 10 ms bin.

- Rolling sums for windows of 100 and 1,000 trades in exact integers, and on 20,000 sampled windows the share where
  pandas and polars (absolute and reference-relative prices) and a two-pass computation return the correctly rounded
  float64 variance (the paper: under 1% for every float method).
- Exact lead–lag cross-products against SciPy's float64 FFT correlation.
- If the public Raya SDK 0.4.0 is on your PATH, `tick.ray` recomputes the window-100 sums and the lead–lag products
  in plain Raya loops and prints checksums equal to `raya_compare_*` in `results.json`.

**Run.** `./run.sh` (a minute on a laptop) or `./run.sh full` (2 million trades).

**Not covered here.** The paper's speed results: the compiler's vector kernels that make these loops fast are on
Raya main, not in the 0.4.0 SDK, which runs the same loops as written.
