"""int8 x int8 matrix products: PyTorch's float32 shortcut against the exact answer, and Riptorch's exact
int8 matmul. Sums of K products of int8 values reach ~K*16,129, beyond float32's 2^24 exact-integer range
once K is a few thousand, so float32 rounds most entries. The exact product is the same integers everywhere."""
import argparse, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "common"))
from fp import sha, report, ErrorLog

p = argparse.ArgumentParser()
p.add_argument("--size", choices=["small", "full"], default="small")
a = p.parse_args()
M = N = 1024 if a.size == "small" else 4096
K = 8192

rng = np.random.default_rng(2026)
res = {"M": M, "N": N, "K": K}
log = ErrorLog()
sr, sc = rng.integers(0, M, 4096), rng.integers(0, N, 4096)   # entries written to errors.csv
def log_mat(case, method, C, ref):
    for r_, c_ in zip(sr, sc):
        log.add(case, method, f"{r_},{c_}", C[r_, c_], int(ref[r_, c_]), C[r_, c_] - ref[r_, c_], "integer units")
import riptorch as rt
try:
    import torch
except ImportError:
    torch = None
# Two data sets: non-negative int8 (like post-ReLU activations and positive weights), where sums pass float32's
# 2^24 exact-integer range, and signed int8, where random signs keep sums small enough for float32 to stay exact.
for label, lo in (("nonnegative", 0), ("signed", -128)):
    A = rng.integers(lo, 128, (M, K), dtype=np.int8)
    B = rng.integers(lo, 128, (K, N), dtype=np.int8)
    ref = np.zeros((M, N), np.int64)
    for k0 in range(0, K, 1024):                     # exact reference in int64, blocked
        ref += A[:, k0:k0 + 1024].astype(np.int64) @ B[k0:k0 + 1024].astype(np.int64)
    r = res[label] = {"exact_sha": sha(ref), "max_abs_entry": int(np.abs(ref).max())}

    if torch is not None:
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        At, Bt = torch.from_numpy(A).to(dev), torch.from_numpy(B).to(dev)
        for name, dt in (("float32", torch.float32), ("float16", torch.float16), ("bfloat16", torch.bfloat16)):
            if dev == "cpu" and dt != torch.float32 and M > 2048:
                continue
            C = (At.to(dt) @ Bt.to(dt)).double().cpu().numpy()
            wrong = int((C != ref).sum())
            r[f"pytorch_{name}_shortcut"] = {"device": dev, "entries_wrong": wrong, "share_wrong": round(wrong / (M * N), 4),
                                            "max_abs_error": float(np.abs(C - ref).max())}
            log_mat(label, f"pytorch_{name}_shortcut_{dev}", C, ref)
        if dev == "cuda":
            C = torch._int_mm(At, Bt).cpu().numpy().astype(np.int64)
            r["pytorch_int_mm"] = {"entries_wrong": int((C != ref).sum()), "sha": sha(C)}
            log_mat(label, "pytorch_int_mm_cuda", C, ref)
    t = time.perf_counter()
    C = (rt.from_numpy(A) @ rt.from_numpy(B)).numpy().astype(np.int64)
    log_mat(label, "riptorch_exact", C, ref)
    r["riptorch_exact"] = {"entries_wrong": int((C != ref).sum()), "sha": sha(C), "s": round(time.perf_counter() - t, 3)}
res["errors"] = log.summary()
report("exact-int8-matmul", res)
for label in ("nonnegative", "signed"):
    r = res[label]
    print(f"Riptorch exact int8 matmul ({label}): {r['riptorch_exact']['entries_wrong']} wrong entries -> "
          f"{'PASS' if r['riptorch_exact']['sha'] == r['exact_sha'] else 'CHECK'}")
