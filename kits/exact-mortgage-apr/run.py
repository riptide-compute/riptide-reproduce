"""Exact mortgage APRs and schedules vs float64 tools, on seeded synthetic loans.
Reproduces the effects in https://riptidecompute.com/whitepapers/exact-mortgage-apr with an independent
implementation of its published method. Arithmetic, not legal advice."""
import argparse, math, os, sys, time
from multiprocessing import Pool
import numpy as np
import numpy_financial as npf
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "common"))
from fp import sha, report, ErrorLog
import loans, exact as X

def float_schedule_total(L, R, n):
    """C1-C3 in float64 dollars, rounding halves up as floor(100x + 0.5)/100 (the 'same rules' float lane)."""
    r = R / 1_200_000
    q = (1 + r) ** n
    P = math.floor(100 * (L / 100 * r * q / (q - 1)) + 0.5) / 100
    B, tot = L / 100, 0.0
    for k in range(n):
        i = math.floor(100 * (B * r) + 0.5) / 100
        if k == n - 1:
            tot += B + i
        else:
            tot += P; B -= P - i
    return round(tot * 100)

def newton(pays, amount, t, f):
    i = 0.005
    for _ in range(60):
        pv = dpv = 0.0
        for k, P in enumerate(pays):
            e = t + k; v = P * (1 + i) ** -e
            pv += v; dpv += -e * v / (1 + i)
        g = 1 + f * i
        F, dF = pv / g - amount, dpv / g - pv * f / g ** 2
        step = F / dF; i -= step
        if abs(step) < 1e-15: break
    return i

def third_decimal(lo, hi):
    a, b = math.floor(lo * 1000 + X.Fraction(1, 2)), math.floor(hi * 1000 + X.Fraction(1, 2))
    return a if a == b else None

def one(args):
    L, R, n, fee, d, setname = args
    pays, total, ties = X.schedule(L, R, n)
    ftotal = float_schedule_total(L, R, n)
    amount = L - fee - X.odd_day_interest(L, R, d)
    out = {"total": total, "ties": ties, "float_total": ftotal}
    t, fn, fd = 1 + d // 30, d % 30, 30
    nc = newton(pays, amount, t, fn / fd)
    out["apr_counted"] = X.apr_percent_bracket(pays, amount, t, fn, fd, nc)
    out["newton_counted"] = nc * 1200                 # float64 Appendix J solve on the exact payments, percent
    if setname == "A":
        nd = newton(pays, amount, 1, 0.0)
        out["apr_disregarded"] = X.apr_percent_bracket(pays, amount, 1, 0, 1, nd)
    # spreadsheet-style: PMT rounded to the cent, then RATE on the first payment only, odd period disregarded
    pmt = round(-npf.pmt(R / 1_200_000, n, L / 100), 2)
    out["sheet_apr"] = float(npf.rate(n, -pmt, amount / 100, 0)) * 1200
    return out

def mid(br): return float((br[0] + br[1]) / 2)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--size", choices=["small", "full"], default="small")
    p.add_argument("--workers", type=int, default=os.cpu_count())
    a = p.parse_args()
    nA, nB = (10_000, 2_000) if a.size == "small" else (1_000_000, 200_000)
    A, B = loans.set_a(nA), loans.set_b(nB)
    jobs = [(int(A[0][k]), int(A[1][k]), int(A[2][k]), int(A[3][k]), int(A[4][k]), "A") for k in range(nA)] + \
           [(int(B[0][k]), int(B[1][k]), int(B[2][k]), int(B[3][k]), int(B[4][k]), "B") for k in range(nB)]
    t0 = time.time()
    with Pool(a.workers) as pool:
        out = pool.map(one, jobs, chunksize=64)
    oa, ob = out[:nA], out[nA:]
    totals = np.array([o["total"] for o in out], np.int64)
    tie_loans = sum(o["ties"] > 0 for o in oa)
    diverge = [o["total"] != o["float_total"] for o in oa]
    gap_bp = np.array([abs(mid(o["apr_counted"]) - mid(o["apr_disregarded"])) * 100 for o in oa])
    third = [(third_decimal(*o["apr_counted"]), third_decimal(*o["apr_disregarded"])) for o in oa]
    undecided = sum(x is None or y is None for x, y in third)
    third_diff = sum(x is not None and y is not None and x != y for x, y in third)
    sheet_vs_disreg = np.array([abs(o["sheet_apr"] - mid(o["apr_disregarded"])) * 100 for o in oa])
    b_err = np.array([abs(o["sheet_apr"] - mid(o["apr_counted"])) * 100 for o in ob])
    log = ErrorLog()
    for k, o in enumerate(oa):
        log.add("A_total_paid", "float64_same_rules", k, o["float_total"], o["total"], o["float_total"] - o["total"], "cents")
        log.add("A_apr_counted", "float64_appendixJ_newton", k, o["newton_counted"], mid(o["apr_counted"]),
                (o["newton_counted"] - mid(o["apr_counted"])) * 100, "bp")
        log.add("A_apr_disregarded", "spreadsheet_pmt_rate(numpy-financial)", k, o["sheet_apr"], mid(o["apr_disregarded"]),
                (o["sheet_apr"] - mid(o["apr_disregarded"])) * 100, "bp")
    for k, o in enumerate(ob):
        log.add("B_apr_counted", "spreadsheet_pmt_rate(numpy-financial)", nA + k, o["sheet_apr"], mid(o["apr_counted"]),
                (o["sheet_apr"] - mid(o["apr_counted"])) * 100, "bp")
    brackets = [(o["apr_counted"][0].numerator, o["apr_counted"][0].denominator) for o in out]
    p61 = (1 << 61) - 1
    check = 0
    for k, tot in enumerate(totals.tolist(), 1):
        check = (check + (tot % p61) * k) % p61
    res = {
        "raya_compare": {"loans": nA + nB, "tie_loans_all_sets": int(sum(o["ties"] > 0 for o in out)),
                         "total_cents": int(sum(totals.tolist())), "checksum": check},
        "loans_set_A": nA, "loans_set_B": nB, "seconds": round(time.time() - t0, 1),
        "exact_totals_sha": sha(totals), "exact_apr_brackets_sha": sha(brackets),
        "half_cent_tie_loans_A": int(tie_loans),
        "float64_same_rules_total_differs_A": int(sum(diverge)),
        "float64_differs_share_A": round(sum(diverge) / nA, 4),
        "all_diverging_are_tie_loans": all(o["ties"] > 0 for o, dv in zip(oa, diverge) if dv),
        "convention_gap_bp_A": {"median": round(float(np.median(gap_bp)), 3), "max": round(float(gap_bp.max()), 2)},
        "third_decimal_differs_A": int(third_diff), "third_decimal_undecided": int(undecided),
        "spreadsheet_vs_exact_disregarded_bp_max_A": round(float(sheet_vs_disreg.max()), 4),
        "setB_spreadsheet_outside_1_8_point": int((b_err > 12.5).sum()),
        "setB_spreadsheet_outside_share": round(float((b_err > 12.5).mean()), 4),
        "setB_max_error_bp": round(float(b_err.max()), 1),
    }
    res["errors"] = log.summary()
    report("exact-mortgage-apr", res)
