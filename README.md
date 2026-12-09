# Reproduce Riptide's results yourself

Every [Riptide whitepaper](https://riptidecompute.com/whitepapers) reports measured results. This repository lets you
check them on your own machine, with public software only, in a few minutes.

The idea in one line: **run a kit, compare your hashes with ours and with a colleague's.** The exact results print the
same SHA-256 on every CPU and GPU. If a float64 or float32 result on your machine prints a different hash from ours,
or from the same script on another machine, that is precision drift in a pipeline you may rely on.

```
git clone https://github.com/riptide-compute/riptide-reproduce
cd riptide-reproduce/kits/exact-vector-search
./run.sh            # small version: a minute or two on a laptop
./run.sh full       # the larger version (a cloud CPU or GPU)
```

Every kit prints, for each baseline it runs, the values that library returned and its error against the exact
answer, and saves every one of them to `errors.csv`, so you can see the other libraries' errors on your own machine.

Each kit has a `README.md` (what you will see, how long it takes, what it costs on a cloud machine), a seeded data
generator, one `run.sh`, and an `EXPECTED.md` with the values we got on AWS Graviton (Arm) and Intel Xeon (x86).
Requirements: Python 3.10+, and for some kits the public [Raya SDK 0.4.0](https://riptidecompute.com/downloads/0.4.0/SHA256SUMS)
(files under `https://riptidecompute.com/downloads/0.4.0/`) or [Riptorch 0.4.0](https://pypi.org/project/riptorch/)
(`pip install riptorch==0.4.0`), installed by `run.sh`.

Kits use the public 0.4.0 releases, which stay installable. Newer Riptorch and Riptide SDK versions are available by
licence or invitation ([riptidecompute.com/access](https://riptidecompute.com/access)); the pinned 0.4.0 installs here
keep working, so every published result can still be checked.

## Kits

| Kit | Paper | What you reproduce | Riptide software used |
|---|---|---|---|
| [exact-vector-search](kits/exact-vector-search) | [Exact vector search](https://riptidecompute.com/whitepapers/exact-vector-search), [Embedding pipelines](https://riptidecompute.com/whitepapers/embedding-pipelines) | PyTorch's fastest brute force (float32 / float16 / bfloat16) against a float64 top-10, and Riptorch's exact index returning the float64 order on every query | Riptorch 0.4.0 |
| [exact-int8-matmul](kits/exact-int8-matmul) | [Exact numbers on GPUs](https://riptidecompute.com/whitepapers/exact-numbers-on-gpus) | int8 products through PyTorch's float32 shortcut against the exact integers; Riptorch's exact int8 matmul | Riptorch 0.4.0 |
| [exact-mortgage-apr](kits/exact-mortgage-apr) | [Exact mortgage APRs](https://riptidecompute.com/whitepapers/exact-mortgage-apr) | half-cent ties that make float64 schedules end on a different total; the gap between the two permitted APR conventions; the spreadsheet method on loans that may not disregard the odd period | Raya SDK 0.4.0 (same cents in Raya) |
| [exact-tick-data](kits/exact-tick-data) | [Exact tick data](https://riptidecompute.com/whitepapers/exact-tick-data) | how often pandas, polars, two-pass float64 return the correctly rounded rolling variance; exact lead–lag cross-products against SciPy's FFT | Raya SDK 0.4.0 (same checksums in Raya) |
| [exact-orbital-advance](kits/exact-orbital-advance) | A Rational Bound-Orbit Theorem for Schwarzschild Geodesics (preprint forthcoming) | the periapsis advance of strong-field orbits, Mercury and Earth satellites as certified pairs of fractions, against SciPy's double-precision quadrature | — (exact reference and float side) |
| [exact-filters](kits/exact-filters) | [Exact signal processing](https://riptidecompute.com/whitepapers/exact-integer-signal-processing) | OpenCV float32 integer-Gaussian filtering and SciPy float64 FFT correlation against the exact integer answers | — (float side and exact reference) |
| [exact-numbers-on-gpus](kits/exact-numbers-on-gpus) | [Exact numbers on GPUs](https://riptidecompute.com/whitepapers/exact-numbers-on-gpus) | how often NumPy and cuBLAS float64 matrix products are correctly rounded | — (float side and exact reference) |
| [bit-identical-training](kits/bit-identical-training) | [Bit-identical training](https://riptidecompute.com/whitepapers/bit-identical-training) | stock PyTorch training giving a different final-weights hash across machines and thread counts | — (stock side) |

## What these kits can and cannot show today

Some results in the papers use Riptide features that are on our development branches, not in the public 0.4.0
releases. Those kits reproduce the float side and the exact reference only, and say so in their README. They are:
the exact training recipe, exact float64 on GPUs from int8, the int8 CNN tensor-core engine, the compiler's
loop-nest kernels and generated vector code (Raya main), the fast exact filter and tick-data kernels, and the
mortgage exact engine's speed. Speed numbers in this repository are informative only; the papers' speed claims
were measured on the machines they name.

## Compare with us

Open an issue with your kit's `errors.csv`, your CPU or GPU model and your library versions. We add every
machine we hear about to the kit's results. To see Riptide on your own workloads,
[request an evaluation](https://riptidecompute.com/evaluate).

## Licence

Scripts: Apache-2.0 (see `LICENSE`). Data: generated by the scripts from fixed seeds; no third-party data is
included. Riptorch and the Raya SDK are installed from their public releases under their own licences.
