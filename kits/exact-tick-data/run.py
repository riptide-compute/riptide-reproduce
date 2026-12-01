"""Market data as small integers: exact rolling VWAP/variance and lead-lag cross-products vs float64 tools.
Seeded synthetic trades shaped like exchange data (prices in ticks, sizes in lots). Reproduces the 'where float
goes wrong' and 'one answer on every machine' parts of https://riptidecompute.com/whitepapers/exact-tick-data."""
import argparse, os, sys, time
from fractions import Fraction
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "common"))
from fp import sha, report, ErrorLog

p = argparse.ArgumentParser(); p.add_argument("--size", choices=["small", "full"], default="small")
a = p.parse_args()
NT = 200_000 if a.size == "small" else 2_000_000          # trades
NS = 20_000 if a.size == "small" else 200_000             # sampled windows for the float check
NB, L = (864_000, 256) if a.size == "small" else (8_640_000, 1024)   # 10 ms bins in a day/10, lags

g = np.random.default_rng(20261201)
steps = g.choice([-2, -1, 0, 1, 2], NT, p=[0.05, 0.25, 0.4, 0.25, 0.05])
price = 9_000_000 + np.cumsum(steps).astype(np.int64)                 # ticks of 0.01
lots = np.maximum(1, np.round(np.exp(g.normal(3.0, 1.6, NT)))).astype(np.int64).clip(1, 1_000_000)
np.savetxt("trades.csv", np.stack([price, lots], 1), fmt="%d", delimiter=",") if a.size == "small" else None
P61 = (1 << 61) - 1
def checksum(v):
    """sum_k (v_k mod P61) * (k+1) mod P61 over a flat int64 array; the Raya scripts print the same number."""
    c = 0
    for k, x in enumerate(v.tolist(), 1):
        c = (c + (x % P61) * k) % P61
    return c

log = ErrorLog()
res = {"trades": NT, "trades_sha": sha(np.stack([price, lots], 1))}

# --- exact rolling sums (integers, prices relative to the first trade so everything fits int64)
p0 = int(price[0]); pr = price - p0
for W in (100, 1000):
    c = lambda x: np.concatenate([[0], np.cumsum(x)])
    sq, spq, sp, sp2 = (c(lots), c(pr * lots), c(pr), c(pr * pr))
    win = lambda s: s[W:] - s[:-W]
    Sq, Spq, Sp, Sp2 = win(sq), win(spq), win(sp), win(sp2)
    num = W * Sp2 - Sp * Sp                                            # variance numerator (ticks^2 * W^2)
    res[f"W{W}_exact_sums_sha"] = sha(np.stack([Sq, Spq, Sp, Sp2], 1))
    if W == 100:
        res["raya_compare_rolling_checksum"] = checksum(np.stack([Sq, Spq, Sp, Sp2], 1).ravel())
    # sample windows; exact variance in price units = num / W^2 * 1e-4, correctly rounded once
    idx = np.sort(g.choice(len(num), NS, replace=False))
    exact = np.array([float(Fraction(int(num[i]), W * W * 10_000)) for i in idx])
    px = price.astype(np.float64) * 0.01                               # what a float pipeline holds
    rel = (price - p0).astype(np.float64) * 0.01
    methods = {}
    try:
        import pandas as pd
        methods["pandas_absolute"] = pd.Series(px).rolling(W).var(ddof=0).to_numpy()[W - 1:]
        methods["pandas_relative"] = pd.Series(rel).rolling(W).var(ddof=0).to_numpy()[W - 1:]
    except ImportError: pass
    try:
        import polars as pl
        methods["polars_absolute"] = pl.Series(px).rolling_var(W, ddof=0).to_numpy()[W - 1:]
        methods["polars_relative"] = pl.Series(rel).rolling_var(W, ddof=0).to_numpy()[W - 1:]
    except ImportError: pass
    v = np.lib.stride_tricks.sliding_window_view(px, W)[idx]
    two_pass = ((v - v.mean(1, keepdims=True)) ** 2).mean(1)
    out = {}
    for name, got in [(n_, arr[idx]) for n_, arr in methods.items()] + [("two_pass", two_pass)]:
        rel_err = np.abs(got - exact) / np.where(exact == 0, 1, exact)
        for j in range(len(idx)):
            log.add(f"variance_W{W}", name, int(idx[j]), float(got[j]), float(exact[j]), float(rel_err[j]), "relative")
        out[name] = {"not_correctly_rounded": round(float((got != exact).mean()), 5), "worst_rel_error": float(rel_err.max())}
    res[f"W{W}_float_variance"] = out

# --- lead-lag: two independent arrival streams, counts per 10 ms bin; exact c_l = sum_k a_k b_{k+l}
a_ = g.poisson(0.8, NB).astype(np.int64); b_ = g.poisson(0.8, NB).astype(np.int64)
t = time.perf_counter()
exact_ll = np.array([int(np.dot(a_[: NB - l], b_[l:])) for l in range(L)], np.int64)
res["leadlag_exact_sha"] = sha(exact_ll); res["raya_compare_leadlag_checksum"] = checksum(exact_ll); res["leadlag_exact_s"] = round(time.perf_counter() - t, 3)
try:
    from scipy.signal import correlate
    f = correlate(b_.astype(np.float64), a_.astype(np.float64), mode="full", method="fft")[NB - 1: NB - 1 + L]
    res["leadlag_scipy_fft_exact_share"] = round(float((f == exact_ll).mean()), 4)
    for l in range(L):
        log.add("leadlag", "scipy_fft_float64", l, float(f[l]), int(exact_ll[l]), float(f[l] - exact_ll[l]), "counts")
    res["leadlag_scipy_fft_rounded_exact_share"] = round(float((np.rint(f).astype(np.int64) == exact_ll).mean()), 4)
except ImportError: pass
if a.size == "small":
    np.savetxt("bins.csv", np.stack([a_, b_], 1), fmt="%d", delimiter=",")
res["errors"] = log.summary()
report("exact-tick-data", res)
