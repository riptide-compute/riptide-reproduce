"""Integer filters on integer data have one exact answer. Counts how often float paths return it:
OpenCV's float32 separable filter with an int8 integer-Gaussian kernel on an 8-bit image, and SciPy's
float64 FFT cross-correlation of two 24-bit signals, each rounded to the nearest integer and compared with
the exact integer result (https://riptidecompute.com/whitepapers/exact-integer-signal-processing)."""
import argparse, os, sys
from math import comb
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "common"))
from fp import sha, report, ErrorLog

p = argparse.ArgumentParser(); p.add_argument("--size", choices=["small", "full"], default="small")
a = p.parse_args()
H = Wd = 1024 if a.size == "small" else 4096
g = np.random.default_rng(13)
img = g.integers(0, 256, (H, Wd), dtype=np.uint8)
res = {"image": [H, Wd]}
log = ErrorLog()
sr = g.integers(0, H - 31, 2000); sc = g.integers(0, Wd - 31, 2000)   # pixels written to errors.csv
import cv2
for K in (3, 7, 15, 31):
    b = np.array([comb(K - 1, j) for j in range(K)], np.float64)
    w = np.maximum(1, np.rint(b / b.max() * 127)).astype(np.int64)      # int8 integer Gaussian taps
    # exact separable integer filter (rows then columns), int64, 'valid' region
    x = img.astype(np.int64)
    rowsum = sum(w[j] * x[:, j:Wd - K + 1 + j] for j in range(K))
    exact = sum(w[j] * rowsum[j:H - K + 1 + j, :] for j in range(K))
    f = cv2.sepFilter2D(img.astype(np.float32), cv2.CV_32F, w.astype(np.float32), w.astype(np.float32),
                        anchor=(0, 0), borderType=cv2.BORDER_CONSTANT)[: H - K + 1, : Wd - K + 1]
    fr = np.rint(f.astype(np.float64))
    for r_, c_ in zip(sr, sc):
        log.add(f"gaussian_{K}x{K}", "opencv_sepFilter2D_float32", f"{r_},{c_}", float(fr[r_, c_]), int(exact[r_, c_]),
                float(fr[r_, c_] - exact[r_, c_]), "integer units")
    res[f"opencv_float32_K{K}"] = {"max_abs_error": float(np.abs(fr - exact).max()),"exact_pixels_share": round(float((np.rint(f.astype(np.float64)) == exact).mean()), 4),
                                   "exact_sha": sha(exact)}
from scipy.signal import correlate
N, L = (65_536, 1024) if a.size == "small" else (65_536, 4096)
s1 = g.integers(-2**23, 2**23, N, dtype=np.int64); s2 = g.integers(-2**23, 2**23, N, dtype=np.int64)
exact = np.array([int(np.dot(s1[: N - l], s2[l:])) for l in range(L)], np.int64)    # exact in int64 (|sum| < 2^63)
fft = correlate(s2.astype(np.float64), s1.astype(np.float64), mode="full", method="fft")[N - 1: N - 1 + L]
for l in range(L):
    log.add("xcorr_24bit", "scipy_fft_float64_rounded", l, float(np.rint(fft[l])), int(exact[l]), float(np.rint(fft[l]) - exact[l]), "integer units")
res["xcorr_24bit"] = {"N": N, "lags": L, "fft_float64_exact_share": round(float((np.rint(fft) == exact).mean()), 4),
                      "exact_sha": sha(exact)}
res["errors"] = log.summary()
report("exact-filters", res)
