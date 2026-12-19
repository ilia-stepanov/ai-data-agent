# Iteration 000: Setup and first LLM call

**Goal:** get a working Python environment on the GPU server, measure the GPUs, and get a first answer from a local LLM.

**You will learn:** how much GPU memory a model needs, why precision (fp32, fp16, bf16) matters, what a token is, and why generating text is slow.

| Step | Time |
|---|---|
| [Quiz before](quiz-before.md) | 5 min |
| [Theory](theory.md) | 5 min |
| Build (below) | 10 min |
| [Quiz after](quiz-after.md) | 5 min |
| [Interview questions](interview-questions.md) | 5 min |

## Before you start

You need the Qwen3-8B model at `~/models/Qwen3-8B`. It is already downloaded on the server.

## Build

### 1. Install the environment (2 min)

```bash
cd ~/ai-data-agent
uv sync
```

`uv` reads [`pyproject.toml`](../../../pyproject.toml), installs Python 3.12 and every package, and pins the exact versions in `uv.lock`.

Look at the `[tool.uv.sources]` section in `pyproject.toml`. It forces PyTorch to come from the **CUDA 12.6** build. The V100 is a Volta GPU (compute capability 7.0), and newer CUDA 13 builds no longer include code for it.

### 2. Check the GPUs (3 min)

```bash
uv run python scripts/check_gpu.py
```

Read [`scripts/check_gpu.py`](../../../scripts/check_gpu.py). It lists the GPUs, then times a large matrix multiply in fp32 and in fp16.

Expected result on the V100:

```
torch.float32   matmul:  13.5 TFLOPS
torch.float16   matmul:  93.1 TFLOPS
```

**Why fp16 is about 7× faster:** the V100 has *Tensor Cores*, special units that multiply fp16 matrices. fp32 runs on the ordinary CUDA cores. Neural networks are mostly matrix multiplies, so this matters a lot.

### 3. Ask the LLM a question (5 min)

```bash
CUDA_VISIBLE_DEVICES=0 uv run python scripts/hello_llm.py
```

`CUDA_VISIBLE_DEVICES=0` lets the script see only GPU 0, so the other seven stay free.

Read [`scripts/hello_llm.py`](../../../scripts/hello_llm.py). It:

1. Loads the tokenizer and the model weights in **fp16**. The weights are stored in bf16, but the V100 has no bf16 hardware.
2. Wraps the question in the model's **chat template**: the special tokens that mark who is speaking.
3. Turns the text into **tokens**, generates up to 200 new tokens, and turns them back into text.

Expected result:

```
Loaded in 36s, GPU memory used: 15.3 GiB
Prompt is 29 tokens
...the answer...
51 tokens in 5.7s = 8.9 tokens/s
```

### 4. Do the memory math (3 min)

Check the 15.3 GiB yourself:

> 8.2 billion parameters × 2 bytes (fp16) = 16.4 GB = 15.3 GiB

Every parameter is one number. fp16 stores a number in 2 bytes, fp32 in 4, int4 in half a byte. So:

| Precision | Qwen3-8B | 70B model |
|---|---|---|
| fp32 | 33 GB | 280 GB |
| fp16 / bf16 | 16 GB | 140 GB |
| int8 | 8 GB | 70 GB |
| int4 | 4 GB | 35 GB |

A real server also needs memory for the **KV cache**, which grows with every token of every conversation.

### 5. Ask why it is slow (2 min)

To make each new token, the GPU reads **all** 16 GB of weights from memory. The V100 reads about 900 GB/s:

> 900 GB/s ÷ 16 GB ≈ 56 tokens/s, the best case for one request

We got about 9. The `transformers` `generate()` loop is simple, not fast. In Iterations 005 and 006 we serve the model with a real inference engine and get much closer to the limit.

This is the key idea of LLM inference: **generating tokens is limited by memory bandwidth, not by compute.**

### 6. Commit

```bash
git add -A
git commit -m "Iteration 000: environment, GPU check, first LLM call"
git push
```

## What you built

- A reproducible Python environment for the V100 GPUs
- A GPU benchmark script
- A first local LLM call, with its memory use and speed measured

**Next:** [Iteration 001, Tokens and generation](../001-tokens-and-generation/)
