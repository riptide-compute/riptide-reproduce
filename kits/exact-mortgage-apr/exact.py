"""Exact reference, from the published method (paper 19, Method): integer cents, half-up rounding, and the
Appendix J equation solved with exact integer comparisons. Pure Python big integers; nothing rounds."""
from fractions import Fraction

D = 1_200_000            # monthly rate r = R / D for R in thousandths of a percent

def half_up(num: int, den: int) -> int:
    """round(num/den) to the nearest integer, halves up (num, den > 0)."""
    return (2 * num + den) // (2 * den)

def payment_cents(L: int, R: int, n: int) -> int:
    # C1: P* = L R (D+R)^n / (D((D+R)^n - D^n)), in cents, nearest cent halves up
    p = (D + R) ** n
    return half_up(L * R * p, D * (p - D ** n))

def schedule(L: int, R: int, n: int):
    """C1-C3: returns (payments list in cents, total paid, number of half-cent-tie months)."""
    P = payment_cents(L, R, n)
    B, pays, ties = L, [], 0
    for k in range(n):
        num = B * R
        if (2 * num) % (2 * D) == D:
            ties += 1
        interest = half_up(num, D)
        if k == n - 1:
            pays.append(B + interest); B = 0
        else:
            pays.append(P); B -= P - interest
    return pays, sum(pays), ties

def odd_day_interest(L: int, R: int, d: int) -> int:
    # C4: L R d / (100,000 * 365), nearest cent, halves up
    return half_up(L * R * d, 100_000 * 365) if d else 0

SHIFT = 56
A_ = 1 << SHIFT

def pv_ge(pays, amount, m: int, t: int, fnum: int, fden: int) -> bool:
    """Is PV(i) >= amount at i = m / 2^56?  Appendix J, single advance, monthly payments, first period of
    t months plus fnum/fden of a month. Exact: fden a^(t+1) sum_k P_k a^k b^(n-1-k) >= A b^(t+n-1) (fden a + fnum m)."""
    a, b = A_, A_ + m
    n = len(pays)
    s = 0
    for k, P in enumerate(pays):          # Horner in b: s = sum_k P_k a^k b^(n-1-k); a^k is a shift
        s = s * b + (P << (SHIFT * k))
    lhs = fden * s << (SHIFT * (t + 1))
    rhs = amount * b ** (t + n - 1) * (fden * a + fnum * m)
    return lhs >= rhs

def apr_bracket(pays, amount, t, fnum, fden, i_guess: float):
    """Exact bracket [lo, hi] (as Fractions of the monthly rate) around the Appendix J root."""
    m0 = max(1, int(i_guess * A_))
    w = 1 << 20
    while True:
        lo, hi = max(0, m0 - w), m0 + w
        if pv_ge(pays, amount, lo, t, fnum, fden) and not pv_ge(pays, amount, hi, t, fnum, fden):
            return Fraction(lo, A_), Fraction(hi, A_)
        w *= 100

def apr_percent_bracket(*args):
    lo, hi = apr_bracket(*args)
    return lo * 1200, hi * 1200          # APR in percent
