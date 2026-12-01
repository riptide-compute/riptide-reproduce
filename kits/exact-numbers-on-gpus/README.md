# Is your float64 matrix product correctly rounded?

Paper: [Exact numbers on current GPUs](https://riptidecompute.com/whitepapers/exact-numbers-on-gpus).

**What you'll see.** float64 matrices A, B (seed 16). 256 sampled entries of A @ B are computed exactly as rational
numbers and rounded once; the kit counts how many NumPy (your CPU's BLAS), PyTorch on the CPU and cuBLAS on your GPU
return exactly that correctly rounded value. The paper measured cuBLAS float64 correctly rounded on 1–8% of sampled
outputs; Riptide's exact path on every one.

**Run.** `./run.sh` (n = 1,024; a minute on a laptop or a free Colab GPU) or `./run.sh full` (n = 8,192; a cloud GPU).

**Not covered here.** Riptide's exact float64 products from int8 tensor cores; they are not in a public release yet.
