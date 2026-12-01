"""Does your fast vector search return the true top-10, in order? Compare PyTorch's fastest brute force
(normalise once, matmul, topk) in float32 / float16 / bfloat16 with Riptorch's exact index, against a float64
reference on the same stored int8 vectors. Synthetic data shaped like an int8 vector store (seeded)."""
import argparse, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "common"))
from fp import sha, report, ErrorLog

p = argparse.ArgumentParser()
p.add_argument("--size", choices=["small", "full"], default="small")
p.add_argument("--device", default="auto", help="cpu, cuda or auto (stock PyTorch only)")
a = p.parse_args()
N, D, Q, K = (200_000, 384, 64, 10) if a.size == "small" else (1_000_000, 384, 256, 10)
CLUSTERS = 2048 if a.size == "small" else 8192

# --- data: unit vectors from Gaussian clusters (spread 0.6), 1% exact duplicates, int8; queries = corpus + noise
rng = np.random.default_rng(7)
centres = rng.standard_normal((CLUSTERS, D)).astype(np.float32)
centres /= np.linalg.norm(centres, axis=1, keepdims=True)
X = centres[rng.integers(0, CLUSTERS, N)] + 0.6 * rng.standard_normal((N, D)).astype(np.float32) / np.sqrt(D)
dup = rng.choice(N, N // 100, replace=False)
X[dup] = X[rng.choice(N, N // 100, replace=False)]
X /= np.linalg.norm(X, axis=1, keepdims=True)
Xq = np.clip(np.rint(X * 127), -127, 127).astype(np.int8)                       # the stored vectors
qi = rng.choice(N, Q, replace=False)
Qf = X[qi] + 0.05 * rng.standard_normal((Q, D)).astype(np.float32) / np.sqrt(D)
Qf /= np.linalg.norm(Qf, axis=1, keepdims=True)
Qq = np.clip(np.rint(Qf * 127), -127, 127).astype(np.int8)

# --- truth: float64 cosine of the stored int8 vectors, top-10, ties by the lowest index
Qd = Qq.astype(np.float64); Qd /= np.linalg.norm(Qd, axis=1, keepdims=True)
cand_s, cand_i = [], []
for c0 in range(0, N, 100_000):                                                 # chunked: float64 never all in memory
    Xd = Xq[c0:c0 + 100_000].astype(np.float64); Xd /= np.linalg.norm(Xd, axis=1, keepdims=True)
    S = Qd @ Xd.T
    part = np.argpartition(-S, 4 * K, axis=1)[:, :4 * K]
    cand_s.append(np.take_along_axis(S, part, 1)); cand_i.append(part + c0)
cand_s, cand_i = np.concatenate(cand_s, 1), np.concatenate(cand_i, 1)
truth = np.array([ci[np.lexsort((ci, -cs))][:K] for cs, ci in zip(cand_s, cand_i)])   # score desc, ties: lowest index

res = {"N": N, "D": D, "queries": Q, "k": K, "truth_sha": sha(truth.astype(np.int64))}
log = ErrorLog()
def log_topk(method, top):
    for qn in range(Q):
        log.add("top10_order", method, qn, top[qn].tolist(), truth[qn].tolist(), int((top[qn] != truth[qn]).sum()), "ranks wrong of 10")

# --- stock PyTorch: the fastest brute force at three precisions
try:
    import torch, torch.nn.functional as F
    dev = ("cuda" if torch.cuda.is_available() else "cpu") if a.device == "auto" else a.device
    for name, dt in (("float32", torch.float32), ("float16", torch.float16), ("bfloat16", torch.bfloat16)):
        Xn = F.normalize(torch.from_numpy(Xq).to(dev).float(), dim=1).to(dt)
        Qn = F.normalize(torch.from_numpy(Qq).to(dev).float(), dim=1).to(dt)
        t = time.perf_counter(); top = torch.topk(Qn @ Xn.T, K).indices
        if dev == "cuda": torch.cuda.synchronize()
        ms = (time.perf_counter() - t) * 1e3
        top = top.cpu().numpy()
        log_topk(f"pytorch_{name}_{dev}", top)
        res[f"pytorch_{name}"] = {"device": dev, "queries_exact_order": int((top == truth).all(1).sum()),
                                  "queries_exact_set": int(sum(set(a_) == set(b_) for a_, b_ in zip(top, truth))),
                                  "ms": round(ms, 2), "sha": sha(top.astype(np.int64))}
except ImportError:
    res["pytorch"] = "not installed"

# --- Riptorch exact index (public 0.4.0 wheel)
import riptorch as rt
xs, qs = rt.from_numpy(Xq), rt.from_numpy(Qq)
rt.similarity_topk(qs[:2], xs, K, metric="cross", exact=True)                    # warm-up
t = time.perf_counter(); r = rt.similarity_topk(qs, xs, K, metric="cross", exact=True); ms = (time.perf_counter() - t) * 1e3
idx = (r[1] if isinstance(r, tuple) else r.indices).numpy()
log_topk("riptorch_exact", idx)
res["riptorch_exact"] = {"queries_exact_order": int((idx == truth).all(1).sum()), "ms": round(ms, 2),
                         "sha": sha(idx.astype(np.int64))}
res["errors"] = log.summary()
report("exact-vector-search", res)
ok = res["riptorch_exact"]["queries_exact_order"] == Q
print(f"\nRiptorch exact: {res['riptorch_exact']['queries_exact_order']}/{Q} queries in the float64 order "
      f"-> {'PASS' if ok else 'CHECK'}")
