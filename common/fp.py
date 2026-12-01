"""Small helpers shared by the kits: a fingerprint of results and a record of the machine."""
import hashlib, json, os, platform, sys


def sha(obj) -> str:
    """SHA-256 of an array, bytes or a JSON-able object, hex, first 16 characters."""
    h = hashlib.sha256()
    if hasattr(obj, "tobytes"):
        import numpy as np
        a = np.ascontiguousarray(obj)
        h.update(str(a.dtype).encode() + str(a.shape).encode())
        h.update(a.tobytes())
    elif isinstance(obj, (bytes, bytearray)):
        h.update(obj)
    else:
        h.update(json.dumps(obj, sort_keys=True, default=str).encode())
    return h.hexdigest()[:16]


def machine() -> dict:
    info = {"python": sys.version.split()[0], "platform": platform.platform(), "machine": platform.machine(),
            "cpu": platform.processor() or "", "threads": os.cpu_count()}
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith(("model name", "CPU part")):
                    info["cpu"] = line.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    for mod in ("numpy", "torch", "riptorch", "scipy", "pandas", "polars", "cv2", "numpy_financial"):
        try:
            m = __import__(mod)
            info[mod] = getattr(m, "__version__", "?")
        except Exception:
            pass
    try:
        import torch
        if torch.cuda.is_available():
            info["gpu"] = torch.cuda.get_device_name(0)
            info["cuda"] = torch.version.cuda
    except Exception:
        pass
    return info


def report(kit: str, results: dict, out: str = "results.json") -> None:
    rec = {"kit": kit, "machine": machine(), "results": results}
    with open(out, "w") as f:
        json.dump(rec, f, indent=2, default=str)
    print(json.dumps(rec, indent=2, default=str))


class ErrorLog:
    """Every value a baseline returned, the exact answer and the error, written to errors.csv, plus a printed
    summary per (case, method): how many items, how many differ from the exact answer, and the largest error."""

    def __init__(self, path: str = "errors.csv"):
        import csv
        self.f = open(path, "w", newline="")
        self.w = csv.writer(self.f)
        self.w.writerow(["case", "method", "item", "value", "exact", "error", "unit"])
        self.stats = {}

    def add(self, case, method, item, value, exact, error, unit=""):
        self.w.writerow([case, method, item, repr(value), repr(exact), repr(error), unit])
        s = self.stats.setdefault((case, method, unit), [0, 0, 0.0])
        s[0] += 1
        err = abs(float(error))
        if err != 0:
            s[1] += 1
        s[2] = max(s[2], err)

    def summary(self) -> list:
        self.f.flush()
        rows = [{"case": c, "method": m, "items": n, "differ_from_exact": d, "max_abs_error": e, "unit": u}
                for (c, m, u), (n, d, e) in self.stats.items()]
        print("\nErrors against the exact answer (every value is in errors.csv):")
        print(f"{'case':<28} {'method':<34} {'items':>9} {'differ':>9}  max |error|")
        for r in rows:
            print(f"{r['case']:<28} {r['method']:<34} {r['items']:>9} {r['differ_from_exact']:>9}  {r['max_abs_error']:.3g} {r['unit']}")
        return rows
