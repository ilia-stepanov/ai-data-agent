# Theory: Iteration 000

What you need to know about GPUs, memory and precision to run an LLM.

## 1. Why GPUs

A neural network is mostly **matrix multiplication**: millions of multiply-and-add operations that do not depend on each other. A CPU has a few dozen powerful cores; a GPU has thousands of simple ones that all do the same operation on different numbers at once. That is exactly what matrix multiplication needs.

**CUDA** is NVIDIA's platform for running code on the GPU. A **kernel** is one function that runs on the GPU, such as "multiply these two matrices". PyTorch ships with thousands of precompiled kernels.

**Compute capability** is the version number of a GPU's feature set. Every library is compiled for a list of capabilities, so this number tells you whether it will run on your GPU:

| Compute capability | Generation | Example GPU | Notes |
|---|---|---|---|
| 6.x | Pascal | P100 | No Tensor Cores |
| **7.0** | **Volta** | **V100** | First Tensor Cores; fp16 only, no bf16 |
| 7.5 | Turing | T4 | |
| 8.x | Ampere | A100 | Adds bf16 |
| 9.0 | Hopper | H100 | Adds fp8 |

In PyTorch the capability appears as `sm_70` ("streaming multiprocessor" 7.0). `torch.cuda.get_arch_list()` lists the ones your PyTorch build supports.

**Driver vs toolkit.** The *driver* (580 here) runs the GPU; `nvidia-smi` shows the newest CUDA version it supports (13.0). The *toolkit* is what code is compiled with. PyTorch brings its own toolkit, chosen by the wheel you install: `cu126` means CUDA 12.6. **CUDA 13 dropped Volta**, so on a V100 you must install a `cu126` build. That is why `pyproject.toml` points uv at the `cu126` index.

## 2. Two numbers that describe a GPU

| | What it measures | V100 |
|---|---|---|
| **Compute** | How many math operations per second (FLOPS) | 15.7 TFLOPS fp32, 125 TFLOPS fp16 with Tensor Cores |
| **Memory bandwidth** | How many bytes per second it can read from its memory | 900 GB/s |
| **Memory size** | How much fits on it | 32 GB |

A task is **compute-bound** if it does a lot of math per byte it reads (training, processing a long prompt). It is **memory-bound** if it reads a lot and does little math with each byte (generating tokens one at a time). Knowing which one you are fighting tells you how to make things faster.

### Measuring GPU speed correctly

- **GPU work is asynchronous.** Python only *queues* work on the GPU and moves on straight away. To time it, call `torch.cuda.synchronize()`, which waits until the GPU has finished. Without it you measure only how long the queuing took.
- **Warm up first.** The first call pays one-time costs: loading kernels, allocating memory, choosing algorithms. Run once before you start the timer.
- **FLOPs of a matrix multiply:** multiplying two n × n matrices takes n³ multiplications and n³ additions, so **2n³ FLOPs**. TFLOPS = 2n³ ÷ seconds ÷ 10¹².
- **Why fp16 is much faster on the V100:** fp32 runs on ordinary CUDA cores (15.7 TFLOPS). fp16 runs on Tensor Cores (125 TFLOPS). Smaller numbers alone would explain only about 2×; Tensor Cores explain the rest. In practice you reach about 75–90% of the rated peak.

## 3. Precision: how numbers are stored

Every model parameter is a number. The format decides its size, range and accuracy.

| Format | Bytes | Range | Precision | Used for |
|---|---|---|---|---|
| **fp32** | 4 | huge | ~7 digits | Default; training on older setups |
| **fp16** | 2 | ±65,504 | ~3 digits | Inference and training on V100 |
| **bf16** | 2 | same as fp32 | ~2 digits | Training and inference on A100 and newer |
| **int8** | 1 | −128 to 127 | whole numbers | Quantized inference |
| **int4** | 0.5 | −8 to 7 | whole numbers | Heavily quantized inference |

A floating-point number has an **exponent** (sets the range) and a **mantissa** (sets the precision). bf16 keeps fp32's 8 exponent bits, so it rarely overflows; fp16 has only 5, so big values can overflow to infinity. That is why bf16 is preferred for training. The V100 does not support bf16 in hardware, so here we use fp16.

**Quantization** stores weights in int8 or int4 with a scale factor, to save memory and bandwidth at a small cost in quality.

## 4. GPU memory math

```
weights memory = parameters × bytes per parameter
```

| Model | fp16 | int4 |
|---|---|---|
| 8B | 16 GB | 4 GB |
| 32B | 64 GB | 16 GB |
| 70B | 140 GB | 35 GB |

At serving time you also need the **KV cache**: for every token in every active conversation, each layer stores a key vector and a value vector, so it does not have to recompute them. It grows with context length × number of users, and can be larger than the weights. Add 10–20% overhead for activations and the framework.

Remember: **1 GB = 10⁹ bytes, 1 GiB = 1024³ bytes.** `nvidia-smi` and PyTorch report GiB. 16.4 GB = 15.3 GiB.

## 5. Why generating text is slow

Each new token needs **all** the weights read from memory once. So, for one request:

```
max tokens per second ≈ memory bandwidth ÷ model size in bytes
V100, Qwen3-8B fp16:  900 GB/s ÷ 16 GB ≈ 56 tokens/s
```

Ways to go faster:
- **Quantization:** fewer bytes to read.
- **Batching:** serve many requests with each read of the weights. That gives more tokens per second in total, though each request is not faster.
- **A better inference engine** (vLLM, llama.cpp, TensorRT-LLM): optimized kernels and smarter memory use.

## 6. A first look at tokens and chat models

Iteration 001 goes deeper. For now:

- **Token:** a piece of text, often part of a word, that the model reads and writes as one unit. In English one token is about ¾ of a word. A **tokenizer** converts text to token IDs and back. It is an ordinary algorithm, so it runs on the CPU.
- **Chat template:** a chat model was trained on one exact format with **special tokens** that mark who is speaking (`<|im_start|>user ... <|im_end|>`). `tokenizer.apply_chat_template()` builds that format from a list of messages. If you skip it, the model is likely to just continue your text instead of answering it.
- **`add_generation_prompt=True`** ends the prompt with the tokens that start the assistant's turn (`<|im_start|>assistant`), so the model writes an answer rather than more of the user's message.
- **Thinking models:** Qwen3 can write its reasoning inside `<think>...</think>` before answering. This helps on hard problems but costs many tokens. `enable_thinking=False` turns it off.
- **Greedy decoding** (`do_sample=False`): always pick the most likely next token, so the same prompt gives the same answer. **Sampling** picks randomly according to the probabilities.
- **bf16 weights on a V100:** Qwen3 is stored in bf16, which the V100 cannot compute with. Loading with `dtype=torch.float16` converts the weights. Both are 2 bytes, so memory use is the same.

## 7. Multi-GPU basics

When a model does not fit on one GPU, you split it:
- **Tensor parallelism:** split each layer's matrices across GPUs; they exchange results after every layer. It needs a fast link like **NVLink**.
- **Pipeline parallelism:** put different layers on different GPUs.

On this DGX-1, GPUs 0–3 share NVLink and one CPU socket, and GPUs 4–7 the other. Keep one model inside one group.

**Choosing GPUs:** `CUDA_VISIBLE_DEVICES=0` makes a program see only GPU 0; `CUDA_VISIBLE_DEVICES=4,5` only GPUs 4 and 5, which the program then calls 0 and 1. It does not turn GPUs off. It is the standard way to give each job its own GPUs on a shared server.

## 8. Reproducible environments

- **pyproject.toml:** what the project needs, with allowed version ranges.
- **Lock file (`uv.lock`):** the exact versions chosen, for every package. Commit it.
- **Virtual environment (`.venv`):** an isolated set of packages for this project only. Never commit it.
- **uv:** a fast tool that does all three. `uv sync` makes `.venv` match the lock file.

**What goes into git:** the code, `pyproject.toml` and `uv.lock`, everything needed to *rebuild* the project. **What stays out**, listed in `.gitignore`: `.venv/`, data, model weights and secrets (`.env`). These are large, can be recreated, or must not be shared.

## Key terms

| Term | Meaning |
|---|---|
| **CUDA** | NVIDIA's platform for running code on its GPUs |
| **Kernel** | A function that runs on the GPU |
| **Compute capability** | Version number of a GPU's features: 6.x Pascal, 7.0 Volta (V100), 7.5 Turing, 8.x Ampere (A100), 9.0 Hopper (H100) |
| **Tensor Core** | GPU unit specialized for fast low-precision matrix multiplication |
| **FLOPS / TFLOPS** | Floating-point operations per second / trillions of them |
| **Memory bandwidth** | Bytes per second the GPU can read from its memory |
| **VRAM** | The GPU's own memory |
| **fp32 / fp16 / bf16** | 32- and 16-bit floating-point formats |
| **Quantization** | Storing weights in fewer bits (int8, int4) to save memory |
| **Parameter** | One learned number in the model; "8B" = 8 billion of them |
| **Inference** | Using a trained model to produce outputs (as opposed to training) |
| **KV cache** | Stored keys and values of earlier tokens, reused for each new token |
| **Compute-bound / memory-bound** | Limited by math speed / by memory reading speed |
| **NVLink** | Fast direct connection between GPUs |
| **NUMA** | Memory layout where each CPU socket has its own nearby memory and devices |
| **Tensor / pipeline parallelism** | Splitting a model across GPUs by matrix / by layer |
| **Lock file** | File that pins the exact versions of every dependency |
| **`sm_70`** | How CUDA names compute capability 7.0 (Volta) |
| **CUDA driver / toolkit** | Software that runs the GPU / software that code is compiled with |
| **Asynchronous execution** | The CPU queues GPU work and continues without waiting for it |
| **Warm-up** | An untimed first run that absorbs one-time startup costs |
| **`CUDA_VISIBLE_DEVICES`** | Environment variable that chooses which GPUs a program can see |
| **Greedy decoding** | Always choosing the most likely next token |
| **Chat template** | The model's format for turning messages into one prompt string |

## Common mistakes

- Timing GPU code without `torch.cuda.synchronize()`, which measures only how long it took to queue the work.
- Measuring without a warm-up run.
- Forgetting the KV cache when sizing GPUs.
- Mixing up GB and GiB.
- Thinking more compute (TFLOPS) speeds up generation. For one user, memory bandwidth matters more.

## Read more

- NVIDIA, *Tesla V100 GPU Architecture* whitepaper: what Tensor Cores are and how they work.
- Hugging Face, *LLM inference optimization* guide in the Transformers documentation.
- Horace He, *Making Deep Learning Go Brrrr From First Principles*: compute-bound vs memory-bound, clearly explained.
- [uv documentation](https://docs.astral.sh/uv/)
