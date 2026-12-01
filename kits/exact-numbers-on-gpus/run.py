"""How often is a float64 matrix product correctly rounded? Samples entries of A @ B (float64 inputs), computes
each one exactly as a rational number and rounds it once, and counts how often NumPy (CPU BLAS) and cuBLAS (GPU)
return that correctly rounded value. Riptide's exact float64 path returns it every time
(https://riptidecompute.com/whitepapers/exact-numbers-on-gpus; ships in the next Riptorch release)."""
import argparse, os, sys
from fractions import Fraction
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "common"))
from fp import sha, report, ErrorLog

p = argparse.ArgumentParser(); p.add_argument("--size", choices=["small", "full"], default="small")
a = p.parse_args()
n = 1024 if a.size == "small" else 8192
S = 256
g = np.random.default_rng(16)
A = g.standard_normal((n, n)); B = g.standard_normal((n, n))
rows, cols = g.integers(0, n, S), g.integers(0, n, S)
exact = np.array([float(sum((Fraction(x) * Fraction(y) for x, y in zip(A[r], B[:, c])), Fraction(0))) for r, c in zip(rows, cols)])
res = {"n": n, "samples": S, "exact_sha": sha(exact)}
log = ErrorLog()
def ulps(v, e):
    return float((v - e) / np.spacing(abs(e))) if e != 0 else float(v)
def score(C, method):
    got = C[rows, cols]
    for j in range(S):
        log.add("matmul_float64", method, f"{rows[j]},{cols[j]}", float(got[j]), float(exact[j]), ulps(got[j], exact[j]), "ulps")
    return {"correctly_rounded": int((got == exact).sum()), "of": S, "sha": sha(got),
            "max_ulps": max(abs(ulps(got[j], exact[j])) for j in range(S))}
res["numpy_cpu"] = score(A @ B, "numpy_cpu_blas")
try:
    import torch
    if torch.cuda.is_available():
        Ct = (torch.from_numpy(A).cuda() @ torch.from_numpy(B).cuda()).cpu().numpy()
        res["cublas_float64"] = score(Ct, "cublas_float64") | {"gpu": torch.cuda.get_device_name(0)}
    res["torch_cpu"] = score((torch.from_numpy(A) @ torch.from_numpy(B)).numpy(), "torch_cpu")
except ImportError:
    pass
res["errors"] = log.summary()
report("exact-numbers-on-gpus", res)
