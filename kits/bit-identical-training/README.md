# Same seed, same data: same weights?

Paper: [Training that gives the same weights on every machine](https://riptidecompute.com/whitepapers/bit-identical-training).

**What you'll see.** A small MLP trained for 200 steps from one seed and one data set (both created on the CPU, so
every run starts from identical bits: the `init_weights_sha` must match ours). The kit prints the SHA-256 of the final
weights with all threads, with one thread, and on your GPU if there is one. With stock PyTorch the final hash usually
changes with the CPU model, the thread count and the GPU. Post yours and compare.

**Run.** `./run.sh` (about a minute on a laptop CPU).

**Not covered here.** The Riptide recipe that gives one hash on every machine; it ships in the next Riptorch release.
