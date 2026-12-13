# Context

## Why

Kaushik is following a learning roadmap for NVIDIA's AI Aerial / 6G tools and has
built a project for each stage. Two of them contain GPU code that has **never run
on a real GPU**, because it was written on a laptop without one. This session
gets the first real results.

## What gets run

### 1. Soft QAM demapper ([cuda-demapper](https://github.com/Kaushik2210/cuda-demapper))

A radio receiver gets noisy points and has to estimate, for each bit, how likely
it is to be 0 or 1. A base station does this millions of times a second. The
project has three CUDA kernels that do the same job:

| Kernel | How |
|---|---|
| `brute` | compares each point with every possible symbol |
| `lut_global` | uses a small lookup table kept in GPU main memory |
| `lut_shared` | same table, copied into fast on-chip shared memory |

They have passed their tests in a CPU simulator. The session answers:

- Are they still correct on real hardware? (step 1)
- How fast is each, and does shared memory actually help? (step 2)
- Does a plain CUDA C++ rewrite of the same three kernels agree with the reference, and is it as
  fast as the Numba version? (step 3, new)

A first run on an RTX 5060 found the table kernels far slower than memory speed. The likely cause
was float64 arithmetic from bare `2.0` constants, now fixed. Rerunning shows whether that was it.

### 2. Scheduler timing ([scheduler-playground](https://github.com/Kaushik2210/scheduler-playground))

Every 0.5 ms a base station decides which user gets which slice of spectrum. On
a CPU, a simple scheduler keeps up with a few hundred users and a learned
(neural) one misses the deadline with only 10. The session measures both on the
CPU and the GPU of the same PC (steps 4 and 5).

## What to expect

Nobody knows the numbers yet. Possible surprises:

- Something fails on the first real run. That is useful: send the log.
- The GPU is **slower** than the CPU for very few users, because starting GPU
  work has a fixed cost. The interesting part is where it overtakes.

## What happens with the results

The zip holds up to four result tables (`gpu_benchmark.md`, `raw_cuda_benchmark.md`,
`speed_cpu.md`, `speed_gpu.md`) and `log.txt`. Kaushik copies the tables into the `results/`
folder of each project and updates the READMEs, naming the GPU they came from.

The two `speed_*.md` files must be compared with each other, from the same PC,
not with the CPU numbers already published from a different laptop.

## Not part of this session

- **pyAerial:** needs Linux and Docker, and NVIDIA does not test it on this kind
  of GPU.
- **Aerial Omniverse Digital Twin:** needs far more GPU memory than a 5060 has.

## If you are using an AI assistant to help

Give it this file and `README.md`. The entry point is `run_all.py`; the code
under test is cloned into `work/`. Report real output only: do not edit the
benchmarks to make a failing step pass.
