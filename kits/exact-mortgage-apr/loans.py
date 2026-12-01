"""Seeded synthetic fixed-rate loans, drawn as the paper describes its sets (independent re-implementation:
the shares you get are close to, not identical with, the paper's). Integers only.
  principal_cents, rate_milli (6.375% -> 6375), n_months, fee_cents, odd_days"""
import numpy as np

def set_a(count: int, seed: int = 20261201):
    g = np.random.default_rng(seed)
    principal = np.exp(g.normal(np.log(350_000), 0.45, count)).clip(50_000, 2_000_000)
    whole = g.random(count) < 0.85
    principal_cents = np.where(whole, np.round(principal) * 100, np.round(principal * 100)).astype(np.int64)
    on_eighth = g.random(count) < 0.75
    rate = np.where(on_eighth, np.round(g.uniform(2.5, 9.0, count) * 8) / 8, g.uniform(2.5, 9.0, count))
    rate_milli = np.round(rate * 1000).astype(np.int64)
    n = g.choice([360, 180, 240, 120], count, p=[0.7, 0.2, 0.05, 0.05]).astype(np.int64)
    fee_cents = np.where(g.random(count) < 0.9, np.round(principal_cents * g.uniform(0, 0.03, count)), 0).astype(np.int64)
    odd = g.integers(0, 31, count).astype(np.int64)
    return principal_cents, rate_milli, n, fee_cents, odd

def set_b(count: int, seed: int = 20261202):
    """Loans that may NOT disregard the odd period under 12 CFR 1026.17(c)(4): short terms with a first period
    22-45 days longer than a month, or 10-30 year terms with 33-59 extra days. A stress set, not a market sample."""
    pc, rm, _, fee, _ = set_a(count, seed)
    g = np.random.default_rng(seed + 1)
    short = g.random(count) < 0.5
    n = np.where(short, g.choice([60, 84], count), g.choice([120, 180, 240, 360], count)).astype(np.int64)
    odd = np.where(short, g.integers(22, 46, count), g.integers(33, 60, count)).astype(np.int64)
    return pc, rm, n, fee, odd
