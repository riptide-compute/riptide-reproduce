"""Train the same small model with the same seed and data, then print the SHA-256 of the final weights.
Run it on two machines (or with --threads 1 and the default) and compare hashes. With stock PyTorch the hash
usually changes with the CPU model, thread count and GPU. (The Riptide recipe that makes it the same everywhere,
from https://riptidecompute.com/whitepapers/bit-identical-training, ships in the next Riptorch release.)"""
import argparse, hashlib, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "common"))
from fp import report
import torch, torch.nn as nn

p = argparse.ArgumentParser()
p.add_argument("--device", default="auto"); p.add_argument("--threads", type=int, default=0)
p.add_argument("--steps", type=int, default=200)
a = p.parse_args()
if a.threads: torch.set_num_threads(a.threads)
dev = ("cuda" if torch.cuda.is_available() else "cpu") if a.device == "auto" else a.device

torch.manual_seed(0)                                # data and init from one CPU stream, so every run starts identical
X = torch.randn(8192, 256); W = torch.randn(256, 10); y = (X @ W + 0.1 * torch.randn(8192, 10)).argmax(1)
model = nn.Sequential(nn.Linear(256, 512), nn.GELU(), nn.LayerNorm(512), nn.Linear(512, 512), nn.GELU(), nn.Linear(512, 10))
init = hashlib.sha256(b"".join(t.detach().numpy().tobytes() for t in model.state_dict().values())).hexdigest()[:16]
model = model.to(dev); X, y = X.to(dev), y.to(dev)
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
for step in range(a.steps):
    i = (step * 256) % 8192
    loss = nn.functional.cross_entropy(model(X[i:i + 256]), y[i:i + 256])
    opt.zero_grad(); loss.backward(); opt.step()
import numpy as np
w = np.concatenate([t.detach().cpu().double().numpy().ravel() for t in model.state_dict().values()])
np.save(f"weights_{dev}_{torch.get_num_threads()}t.npy", w)
h = hashlib.sha256(b"".join(t.detach().cpu().numpy().tobytes() for t in model.state_dict().values())).hexdigest()[:16]
report("bit-identical-training", {"device": dev, "threads": torch.get_num_threads(), "steps": a.steps,
                                  "init_weights_sha": init, "final_weights_sha": h, "final_loss": loss.item()})
print(f"\nstock PyTorch on {dev} with {torch.get_num_threads()} threads: final weights {h}")
