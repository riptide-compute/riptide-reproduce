"""Writes the same seeded loans to loans.csv for the Raya version (schedule.ray)."""
import sys
import loans
size = sys.argv[1] if len(sys.argv) > 1 else "small"
nA, nB = (10_000, 2_000) if size == "small" else (1_000_000, 200_000)
with open("loans.csv", "w") as f:
    for s in (loans.set_a(nA), loans.set_b(nB)):
        for k in range(len(s[0])):
            f.write(f"{s[0][k]},{s[1][k]},{s[2][k]}\n")
