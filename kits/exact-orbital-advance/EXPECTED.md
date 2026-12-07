# Expected results (`./run.sh`)

Apple M1 Pro, Python 3.13, SciPy 1.16.3, mpmath 1.3.0. The exact results are the same fractions on every machine
(fingerprint `53d3671dd57bee3b`); only the double-precision quadrature digits can differ between CPUs and SciPy builds.

| Case | Exact result | Comparison |
|---|---|---|
| Series coefficients | order 1: 3/2; order 2: (3/16)(18 + e²) | equal as fractions |
| Turning points 22M, 9M | T = 1.37719338342819404617…, width 6.2e-109 | contains the 200-digit integral; 90-digit classical integral agrees to 47 digits |
| 12M, 8M | T = 1.63679897864458914165…, width 1.1e-70 | contains; 47 digits |
| 30M, 7M | T = 1.47162942257426352108…, width 2.5e-78 | contains; 47 digits |
| 100M, 10M | T = 1.22586906611594649730…, width 3.4e-151 | contains; 47 digits |
| 22M, 9M rational values | p = 396/31, e = 13/31, ε = 31/198, A = 46/99, B = 59/99; (dφ/dt)² = 1458/215, 66/235, 14406/4181, 198/23 at t = 1/3, 2, −5/7, 0 | — |
| Mercury, first order | a 39-digit fraction = 42.9807246311″ per century | — |
| GPS (26,559.7 km, e = 0.01) | T − 1 = 5.010001908466e-10, width 1e-27 | plain quadrature 3.3 digits, weighted 6.9 |
| LAGEOS (12,270 km, 0.0045) | 1.084380894246e-09, width 1e-26 | 4.4, 6.5 |
| Galileo (27,977.6 km, 0.16) | 4.880562659981e-10, width 1e-27 | 2.9, 6.3 |

The 47 digits of the classical integral are its limit at 90-digit working precision, set by the square-root endpoint
singularities; the series has none.
