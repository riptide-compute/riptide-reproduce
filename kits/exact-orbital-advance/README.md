# Exact periapsis advance: Schwarzschild orbits between two rationals

Paper: *A Rational Bound-Orbit Theorem for Schwarzschild Geodesics — Exact Computation in General Relativity, Part I* (S. Torres, Riptide; preprint forthcoming).

**What you'll see.** The azimuth a bound orbit sweeps per radial period, in turns, computed as a series with rational
coefficients and a proven tail bound, so every result is a pair of exact fractions that contains the true value. The kit
checks the known first- and second-order coefficients, encloses four strong-field orbits to 70–150 digits and compares
them with 200-digit and 90-digit numerical integrals, gives Mercury's first-order advance as an exact fraction, and sets
the certified advance of GPS, LAGEOS and Galileo orbits against SciPy's double-precision quadrature of the classical
integral (3–7 correct digits).

**Run.** `./run.sh` (under a minute on a laptop).

**Output.** `errors.csv`: each case's exact lower bound, enclosure width, and the float values with their correct digits.
`widths.csv`: the enclosure width against the number of terms (the paper's Fig. 2).

**Software.** Python's `fractions` for every exact result; SciPy and mpmath only for the comparisons.
