# Exact vector search: does your fast search return the true top-10?

Paper: [Exact vector search](https://riptidecompute.com/whitepapers/exact-vector-search) and
[Embedding pipelines](https://riptidecompute.com/whitepapers/embedding-pipelines).

**What you'll see.** 200,000 stored int8 vectors (384 dimensions, clustered, 1% exact duplicates, seed 7) and 64
queries. For each query, the float64 top-10 of the stored vectors (ties to the lowest index) is the truth. PyTorch's
fastest brute force (normalise once, matmul, `topk`) is scored in float32, float16 and bfloat16; Riptorch 0.4.0's
exact index (`similarity_topk(..., metric="cross", exact=True)`) is scored the same way. You get, per method, how many
queries came back in exactly the float64 order, and a hash of the returned indices.

**Run.** `./run.sh` (small, a minute or two on a laptop CPU) or `./run.sh full` (1,000,000 vectors, 256 queries;
a cloud box or GPU). On a CUDA machine the PyTorch rows run on the GPU.

**The hook.** The Riptorch hash is the same on every machine. Compare your float16/bfloat16 counts and hashes with
`EXPECTED.md` and with a colleague's GPU.

**Not covered here.** The papers' speed tables (8–50 million vectors on data-centre GPUs).
