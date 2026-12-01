# Exact mortgage APRs and schedules

Paper: [Exact mortgage APRs and amortization](https://riptidecompute.com/whitepapers/exact-mortgage-apr).
Arithmetic, not legal advice.

**What you'll see.** Seeded synthetic loans drawn as the paper describes its two sets (this is an independent
implementation, so the shares are close to the paper's, not identical). The exact reference follows the paper's
published method: integer cents with halves rounded up (C1–C3), and the Appendix J equation solved with exact integer
comparisons, once with the odd first period counted and once disregarded (12 CFR 1026.17(c)(4)). It reports:

- loans with a month of exactly half a cent of interest, and how many float64 schedules with the *same* rounding rules
  end on a different total (the paper: 7.2% of loans, all of them tie loans);
- the APR gap between the two permitted conventions (median and maximum, in basis points) and how often the
  disclosed third decimal differs;
- the spreadsheet method (PMT rounded to the cent, then RATE) against the exact APR of the convention it implements,
  and on loans that may not disregard the odd period (set B), how many fall outside the 1/8-point tolerance.

Then, if the public Raya SDK 0.4.0 is on your PATH, `schedule.ray` recomputes every schedule in Raya and prints the
same total cents and checksum as the Python reference.

**Run.** `./run.sh` (12,000 loans; a few minutes on a laptop) or `./run.sh full` (1.2 million loans; a 32-core box,
about $1 on AWS). `python run.py --workers N` sets the processes.

**Not covered here.** Adjustable-rate loans, QuantLib, the higher-priced-line tests and the Riptide engine's speed.
