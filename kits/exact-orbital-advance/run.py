"""Exact periapsis advance of Schwarzschild orbits: reproduce every number in
"A Rational Bound-Orbit Theorem for Schwarzschild Geodesics" (S. Torres, Riptide).

The theorem: for a bound orbit with turning points u_a = (1 - e)/p, u_p = (1 + e)/p (u = 1/r, G = c = 1),
eps = 2M/p and q = eps (3 + e) < 1, the azimuth swept per radial period, in turns, is

    T = sum_k C(2k, k) (eps/4)^k <(3 + e kappa)^k>,   <kappa^j> = C(j, j/2)/2^j (j even), 0 (j odd),

with every term positive and at most q^k, so after K terms T lies in [S_K, S_K + q^K/(1 - q)]. Everything below the
line "exact" is computed with Python's fractions (exact rationals, no floating point); the float side uses SciPy's
quadrature in double precision, and mpmath at 90-120 digits as an independent check.

    python run.py
"""
import csv
import hashlib
import math
import warnings
from fractions import Fraction as F
from math import comb

import mpmath as mp
from scipy.integrate import quad


# --- exact: the theorem -----------------------------------------------------------------------------------------------
def orbit(M, r_far, r_close):
    p = 2 * r_far * r_close / (r_far + r_close)
    e = (r_far - r_close) / (r_far + r_close)
    eps = 2 * M / p
    return p, e, eps, eps * (3 + e)


def moment(j):
    return F(comb(j, j // 2), 2**j) if j % 2 == 0 else F(0)


def enclosure(M, r_far, r_close, K):
    """[lower, upper] rationals that contain T, from K terms of the series and the tail bound q^K/(1 - q)."""
    p, e, eps, q = orbit(M, r_far, r_close)
    assert q < 1, "not a bound orbit that turns at periapsis"
    s = F(0)
    for k in range(K):
        avg = sum(F(comb(k, i)) * 3 ** (k - i) * e**i * moment(i) for i in range(k + 1))   # <(3 + e kappa)^k>
        s += F(comb(2 * k, k), 4**k) * eps**k * avg
    return s, s + q**K / (1 - q)


def fingerprint(fracs):
    h = hashlib.sha256(";".join(f"{x.numerator}/{x.denominator}" for x in fracs).encode())
    return h.hexdigest()[:16]


def show(x, digits=20):
    return mp.nstr(mp.mpf(x.numerator) / x.denominator, digits)


rows = []
exact_values = []
mp.mp.dps = 200
warnings.simplefilter("ignore")   # SciPy warns that double precision cannot reach its tolerance: that is the point of Sec. 5

# 1. known coefficients: T = 1 + (3/2) eps + (3/16)(18 + e^2) eps^2 + ...
print("1. Series coefficients (exact): order 1 is 3/2, order 2 is (3/16)(18 + e^2)")
for e in (F(0), F(13, 31), F(1, 2)):
    c1 = F(comb(2, 1), 4) * (3 + 0)           # k = 1: C(2,1)/4 <3 + e kappa> = (1/2)*3
    c2 = F(comb(4, 2), 16) * (9 + e * e * moment(2))
    ok = c1 == F(3, 2) and c2 == F(3, 16) * (18 + e * e)
    print(f"   e = {e}: order-1 coefficient {c1}, order-2 coefficient {c2}: matches {ok}")
    exact_values += [c1, c2]

# 2. strong-field orbits (M = 1): enclosure vs high-precision quadrature
print("\n2. Strong-field orbits (M = 1): 400-term enclosure vs 200-digit average and 90-digit classical integral")
for rf, rc in ((F(22), F(9)), (F(12), F(8)), (F(30), F(7)), (F(100), F(10))):
    lo, hi = enclosure(F(1), rf, rc, 400)
    p, e, eps, q = orbit(F(1), rf, rc)
    E, Ee = mp.mpf(eps.numerator) / eps.denominator, mp.mpf(e.numerator) / e.denominator
    avg = mp.quad(lambda t: 1 / ((1 + t * t) * mp.sqrt(1 - E * (3 + Ee * (1 - t * t) / (1 + t * t)))),
                  [-mp.inf, -1, 0, 1, mp.inf]) / mp.pi
    inside = mp.mpf(lo.numerator) / lo.denominator <= avg <= mp.mpf(hi.numerator) / hi.denominator
    with mp.workdps(90):
        ua, up = mp.mpf(1) / rf, mp.mpf(1) / rc
        u3 = mp.mpf(1) / 2 - ua - up
        classical = mp.quad(lambda c: 1 / mp.sqrt(1 - c * c) / mp.sqrt(2 * (u3 - ((ua + up) / 2 + (up - ua) / 2 * c))),
                            [-1, 0, 1]) / mp.pi
        agree = -mp.log10(abs(classical - mp.mpf(lo.numerator) / lo.denominator))
    print(f"   turning points {rf}M, {rc}M (q = {float(q):.4f}): T = {show(lo, 22)}...  width {float(hi - lo):.1e}; "
          f"contains the 200-digit value: {inside}; classical integral agrees to {float(agree):.0f} digits")
    rows.append({"case": f"strong field {rf}M/{rc}M", "exact_lower": show(lo, 40), "width": f"{float(hi - lo):.3e}",
                 "check": "inside" if inside else "OUTSIDE", "classical_digits": f"{float(agree):.0f}"})
    exact_values += [lo, hi]

# 3. the (22M, 9M) orbit's rational values
p, e, eps, q = orbit(F(1), F(22), F(9))
A, B = 1 - eps * (3 + e), 1 - eps * (3 - e)
rates = [F(4) / ((1 + t * t) * (A + B * t * t)) for t in (F(1, 3), F(2), F(-5, 7), F(0))]
print(f"\n3. Turning points 22M, 9M: p = {p}, e = {e}, eps = {eps}, A = {A}, B = {B}; "
      f"(dphi/dt)^2 at t = 1/3, 2, -5/7, 0: {', '.join(map(str, rates))}")
exact_values += [p, e, eps, A, B] + rates

# 4. Mercury, first order: (3/2) eps turns per orbit, times orbits per century, times 1 296 000 arcsec per turn
C = F(299792458)
GMs = F(132712440018) * 10**9                     # m^3/s^2 (IAU 2015 nominal)
a, ecc = F("57909050e3"), F("0.205630")           # m
P = F("87.969")                                   # days (sidereal period)
M = GMs / C**2
p_m = a * (1 - ecc * ecc)
first = F(3) * M / p_m * (F(36525) / P) * 1296000
print(f"\n4. Mercury, first order: exact rational of {len(str(first.numerator))} digits = {float(first):.10f} arcsec per century")
exact_values.append(first)

# 5. satellites: certified series (3 terms) vs double-precision quadrature of the classical integral
print("\n5. Earth satellites: advance per radial period (turns), certified series vs float64 quadrature")
GMe = F("398600.4418e9")
Me = GMe / C**2
for name, a_km, e_s in (("GPS", F(265597, 10), F(1, 100)), ("LAGEOS", F(12270), F(45, 10000)), ("Galileo", F(279776, 10), F(16, 100))):
    a_m = a_km * 1000
    rf, rc = a_m * (1 + e_s), a_m * (1 - e_s)
    lo, hi = enclosure(Me, rf, rc, 3)
    adv = (lo + hi) / 2 - 1
    ua, up, m = 1 / float(rf), 1 / float(rc), float(Me)
    u3 = 1 / (2 * m) - ua - up
    plain, _ = quad(lambda u: 1 / math.sqrt(2 * m * (u - ua) * (up - u) * (u3 - u)), ua, up, epsabs=0, epsrel=2e-14, limit=400)
    weighted, _ = quad(lambda u: 1 / math.sqrt(2 * m * (u3 - u)), ua, up, weight="alg", wvar=(-0.5, -0.5), epsabs=0, epsrel=2e-14)
    out = []
    for v in (plain, weighted):
        adv_q = v / math.pi - 1
        rel = abs(adv_q - float(adv)) / float(adv)
        out.append((adv_q, -math.log10(rel) if rel else 16.0))
    print(f"   {name:8s} series {float(adv):.12e} (width {float(hi - lo):.0e}); plain quadrature {out[0][0]:.12e} "
          f"({out[0][1]:.1f} digits); weighted {out[1][0]:.12e} ({out[1][1]:.1f} digits)")
    rows.append({"case": name, "exact_lower": show(lo - 1, 30), "width": f"{float(hi - lo):.3e}",
                 "float_plain": repr(out[0][0]), "plain_digits": f"{out[0][1]:.1f}",
                 "float_weighted": repr(out[1][0]), "weighted_digits": f"{out[1][1]:.1f}"})
    exact_values += [lo, hi]

# 6. the bracket-width figure: width q^K/(1 - q) for K = 1..40
GPS_a = F(265597, 10) * 1000
fig_orbits = (("12M/8M", F(1), F(12), F(8)), ("22M/9M", F(1), F(22), F(9)), ("100M/10M", F(1), F(100), F(10)),
              ("Mercury", M, a * (1 + ecc), a * (1 - ecc)), ("GPS", Me, GPS_a * F(101, 100), GPS_a * F(99, 100)))
with open("widths.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["K"] + [n for n, *_ in fig_orbits])
    qs = [orbit(m, rf, rc)[3] for _, m, rf, rc in fig_orbits]
    for K in range(1, 41):
        w.writerow([K] + [f"{float(q**K / (1 - q)):.6e}" for q in qs])
print("\n6. Written widths.csv (the enclosure width against K, the paper's Fig. 2)")

with open("errors.csv", "w", newline="") as f:
    keys = sorted({k for r in rows for k in r})
    w = csv.DictWriter(f, fieldnames=["case"] + [k for k in keys if k != "case"])
    w.writeheader()
    w.writerows(rows)
print(f"\nExact results fingerprint (identical on every machine): {fingerprint(exact_values)}")
print("Written errors.csv (exact enclosures and the float values with their correct digits).")
