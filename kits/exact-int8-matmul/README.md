# Exact int8 matrix products vs the float32 shortcut

Paper: [Exact numbers on GPUs](https://riptidecompute.com/whitepapers/exact-numbers-on-gpus).

**What you'll see.** Random int8 matrices with K = 8,192 (seed 2026). A product of K int8 pairs can reach about
134 million, beyond float32's exact-integer range of 2²⁴, so `A.float() @ B.float()` rounds most entries. The kit
counts wrong entries for PyTorch's float32/float16/bfloat16 shortcuts (and `torch._int_mm` on a GPU) against an exact
int64 reference, and checks Riptorch 0.4.0's int8 matmul, which returns the exact integers.

**Run.** `./run.sh` (1,024 × 8,192 × 1,024; a minute) or `./run.sh full` (4,096 × 8,192 × 4,096).
