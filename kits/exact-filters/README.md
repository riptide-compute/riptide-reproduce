# Exact integer filters: how often do the float paths get the integer answer?

Paper: [Exact integer signal processing](https://riptidecompute.com/whitepapers/exact-integer-signal-processing).

**What you'll see.** A seeded 8-bit image filtered with integer-Gaussian int8 kernels of 3, 7, 15 and 31 taps:
OpenCV's float32 separable filter, rounded to the nearest integer, against the exact integer sum (and its hash).
Two 24-bit signals cross-correlated with SciPy's float64 FFT, rounded, against the exact integer products.

**Run.** `./run.sh` (a minute) or `./run.sh full` (4,096² image, 4,096 lags).

**Not covered here.** Riptide's fast exact filter kernels and their speed; they are not in a public release yet.
