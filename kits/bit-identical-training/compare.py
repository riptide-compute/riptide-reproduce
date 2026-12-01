"""After run.sh: for every pair of runs, how far apart are the final weights? No exact reference exists for float
training, so the error printed is each run's difference from the 1-thread CPU run (written to errors.csv)."""
import glob, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "common"))
from fp import ErrorLog
ref = np.load("weights_cpu_1t.npy")
log = ErrorLog()
for f in sorted(glob.glob("weights_*.npy")):
    w = np.load(f)
    d = w - ref
    for j in np.flatnonzero(d)[:5000]:
        log.add("final_weights_vs_1thread_cpu", f[8:-4], int(j), float(w[j]), float(ref[j]), float(d[j]), "")
    print(f"{f[8:-4]:<16} weights differing from the 1-thread CPU run: {int((d != 0).sum())} of {d.size}, max |diff| {float(np.abs(d).max()):.3g}")
log.summary()
