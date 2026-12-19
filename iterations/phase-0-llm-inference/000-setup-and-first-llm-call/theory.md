# Theory: Iteration 000

What you need to know about graphics cards, memory and number formats to run a language model. No background needed: every new word is explained the first time it appears.

**Quick reminder.** An **LLM** (large language model) is a program that has learned, from a huge amount of text, to guess the next piece of text. It is made of billions of numbers called **parameters** or **weights**, learned during training. Qwen3-8B, the model we use, has about 8 billion ("8B"). Using a finished model to get answers is called **inference** (as opposed to **training**, which is how the model learned).

## 1. Why GPUs

Running an LLM is mostly one kind of maths: **matrix multiplication**. A **matrix** is a table of numbers. Multiplying two big matrices means doing millions of small "multiply two numbers, add to a total" steps. The important part: those steps do not depend on each other, so they can all be done at the same time.

- A **CPU** (the computer's main processor) has a few dozen powerful **cores** (a core is one calculating unit). Like a few professors: very clever, but there are only a few of them.
- A **GPU** (graphics card) has thousands of simple cores that all do the same operation on different numbers at once. Like a stadium full of students each doing one multiplication. For matrix multiplication, the stadium wins by far.

**CUDA** is NVIDIA's software that lets programs run their own code on NVIDIA GPUs. A **kernel** is one small program that runs on the GPU, for example "multiply these two matrices". **PyTorch** (the main Python package for AI maths) comes with thousands of ready-made kernels.

**Compute capability** is the version number of a GPU's set of features. Code for the GPU is **compiled** (translated into the GPU's own machine language) for a list of compute capabilities. If your GPU's number is not on that list, the code will not run on it. Like an app that only supports iPhones from a certain year on.

| Compute capability | Generation (NVIDIA's name) | Example GPU | Notes |
|---|---|---|---|
| 6.x | Pascal | P100 | No Tensor Cores |
| **7.0** | **Volta** | **V100 (ours)** | First Tensor Cores; fp16 only, no bf16 |
| 7.5 | Turing | T4 | |
| 8.x | Ampere | A100 | Adds bf16 |
| 9.0 | Hopper | H100 | Adds fp8 |

(Tensor Cores, fp16 and bf16 are explained below.)

In PyTorch, compute capability 7.0 is written **`sm_70`** (sm = streaming multiprocessor, NVIDIA's name for a group of GPU cores). `torch.cuda.get_arch_list()` shows which ones your PyTorch supports.

**Driver vs toolkit.** Two different pieces of NVIDIA software:

- The **driver** is the software that lets the operating system talk to the GPU. Ours is version 580. The command `nvidia-smi` shows the newest CUDA version this driver can handle (13.0).
- The **toolkit** is what GPU code is compiled with. PyTorch brings its own toolkit inside the package. Which one depends on the PyTorch **wheel** you install (a wheel is a ready-to-install package file). `cu126` means "built with CUDA 12.6".

**CUDA 13 dropped Volta**: PyTorch built with CUDA 13 contains no code for compute capability 7.0. So on our V100 we must install a `cu126` build. That is why `pyproject.toml` tells uv to download PyTorch from the `cu126` **index** (an index is a download server for packages).

## 2. The numbers that describe a GPU

| | What it measures | V100 |
|---|---|---|
| **Compute** | How many calculations per second, in **FLOPS** (floating-point operations per second). **TFLOPS** = trillions of them | 15.7 TFLOPS in fp32, 125 TFLOPS in fp16 with Tensor Cores |
| **Memory bandwidth** | How many bytes per second the GPU can read from its memory | 900 GB/s |
| **Memory size** | How much fits in the GPU's own memory (called **VRAM**) | 32 GB |

A job is **compute-bound** when the calculating is the slow part: it does a lot of maths for each number it reads. Example: training, or reading a long prompt all at once.

A job is **memory-bound** when reading the data is the slow part: it reads a lot and does only a little maths with each number. Example: writing tokens one at a time, where every token needs all 16 GB of weights read but only a little maths on each.

Analogy: a cook who is very fast at chopping but whose ingredients are in a basement. If each dish needs one onion but ten trips downstairs, a faster knife does not help: the stairs are the limit. Knowing which one is your limit tells you what to improve.

### Measuring GPU speed correctly

- **GPU work is asynchronous** (it does not make you wait). When Python tells the GPU "multiply these", it only puts the job in a queue and moves on at once, while the GPU is still working. To time the real work, call **`torch.cuda.synchronize()`**, which waits until the GPU has finished everything. Without it, you only measure how long it took to put the job in the queue, which is almost nothing.
- **Warm up first.** The very first run pays one-time costs: loading the kernels, reserving memory, picking the best method. Like the first time you open an app, it is slower. So run the job once, *then* start the timer. This untimed first run is called a **warm-up**.
- **Counting FLOPs of a matrix multiply.** Multiplying two n × n matrices (n rows, n columns) takes n³ multiplications and about n³ additions, so **2n³ operations**. Speed in TFLOPS = 2n³ ÷ seconds ÷ 10¹² (10¹² = one trillion). Example: n = 8192 gives 2 × 8192³ ≈ 1.1 trillion operations. If that takes 0.0118 seconds, the speed is 1.1 ÷ 0.0118 ≈ 93 TFLOPS.
- **Why fp16 is so much faster on the V100.** fp32 runs on the ordinary cores (CUDA cores, 15.7 TFLOPS). fp16 runs on **Tensor Cores**, special circuits that only do matrix multiplication in small number formats (125 TFLOPS). Half-size numbers alone would explain only about 2× faster; the Tensor Cores explain the rest. In real measurements you reach about 75–90% of the advertised top speed, which is why we saw 93, not 125.

## 3. Precision: how numbers are stored

Every parameter is a number with a decimal point, like 0.0371 or -1.25. The **format** decides how many bytes it takes, how big it can get (**range**) and how many digits are kept (**precision**). One **byte** = 8 **bits** (a bit is a single 0 or 1).

| Format | Bytes | Range (biggest number) | Precision | Used for |
|---|---|---|---|---|
| **fp32** | 4 | huge (about 3 × 10³⁸) | about 7 digits | The default; training on older systems |
| **fp16** | 2 | 65,504 | about 3 digits | Running and training on V100 |
| **bf16** | 2 | same as fp32 | about 2 digits | Training and running on A100 and newer |
| **int8** | 1 | −128 to 127 | whole numbers only | Shrunk (quantized) models |
| **int4** | 0.5 | −8 to 7 | whole numbers only | Heavily shrunk models |

("fp" = floating point, "bf" = brain float, named after Google Brain who invented it, "int" = integer, a whole number.)

A floating-point number is stored like scientific notation, 1.25 × 2³: an **exponent** (the power, which sets how big or small the number can be) and a **mantissa** (the digits, which set the precision).

- **bf16** keeps fp32's 8 exponent bits, so it can hold numbers just as big, but keeps fewer digits.
- **fp16** has only 5 exponent bits, so its biggest number is 65,504. Anything bigger **overflows**: it becomes "infinity" and breaks the calculation. Like a car's odometer that cannot go past 99,999.

That is why bf16 is preferred for training. But the V100 has no circuits for bf16, so on our server we use fp16.

**Quantization** means storing weights in fewer bits (int8 or int4) plus a **scale factor** (one number that converts them back to roughly the original values). The model gets 2–4× smaller and faster, and loses a little quality. Like saving a photo as a smaller JPEG.

## 4. GPU memory math

```
memory for the weights = number of parameters × bytes per parameter
```

Example: 8 billion parameters × 2 bytes (fp16) = 16 billion bytes = 16 GB.

| Model | fp16 | int4 |
|---|---|---|
| 8B | 16 GB | 4 GB |
| 32B | 64 GB | 16 GB |
| 70B | 140 GB | 35 GB |

When a model is answering people, it also needs the **KV cache**. As the model reads each token, every one of its **layers** (the model is a stack of about 36 processing steps, called layers) computes two lists of numbers for that token, called the **key** and the **value**. The KV cache stores them, so they are not recomputed for every new token. It grows with the length of each conversation × the number of conversations at once, and can become bigger than the weights. Add another 10–20% for working memory and the software itself.

**GB vs GiB:** 1 GB = 10⁹ = 1,000,000,000 bytes. 1 GiB = 1024³ = 1,073,741,824 bytes. `nvidia-smi` and PyTorch report GiB. So 16.4 GB = 15.3 GiB: the same amount in a different unit.

## 5. Why generating text is slow

To write each new token, the GPU must read **all** the weights from its memory once. So for one request:

```
best possible tokens per second ≈ memory bandwidth ÷ model size in bytes
V100, Qwen3-8B in fp16:  900 GB/s ÷ 16 GB ≈ 56 tokens/s
```

How to read it: if the GPU can read 900 GB per second and each token needs 16 GB read, it can make at most 900 ÷ 16 ≈ 56 tokens per second, no matter how fast it calculates.

Ways to go faster:

- **Quantization:** smaller weights mean fewer bytes to read per token. int4 weights are 4 GB, so the limit becomes about 225 tokens/s.
- **Batching:** answer many requests with each read of the weights. Like a bus instead of a car: the trip takes as long, but many people travel. The total tokens per second goes up a lot, though each single answer is not faster.
- **A better inference engine** (a program built only for running models fast, such as vLLM, llama.cpp or TensorRT-LLM): it uses faster kernels and manages memory more cleverly.

## 6. A first look at tokens and chat models

Iteration 001 goes deeper. For now:

- **Token:** a piece of text, often part of a word, that the model reads and writes as one unit. In English one token is about ¾ of a word. A **tokenizer** turns text into token numbers (IDs) and back. It is simple lookup work, so it runs on the CPU.
- **Chat template:** a chat model was trained on conversations written in one exact format, with **special tokens** (markers that are not real text) showing who is speaking: `<|im_start|>user ... <|im_end|>`. The function `tokenizer.apply_chat_template()` builds that format from a list of messages. If you skip it, the model will probably just continue your text instead of answering it.
- **`add_generation_prompt=True`** adds `<|im_start|>assistant` at the end of the prompt (the **prompt** is everything you send to the model). That is like writing "Assistant:" and leaving the rest blank, so the model writes an answer instead of more of the user's message.
- **Thinking models:** Qwen3 can first write its reasoning inside `<think>...</think>`, then answer. This helps with hard problems but costs many extra tokens and time. `enable_thinking=False` turns it off.
- **Greedy decoding** (`do_sample=False`): always pick the most likely next token, so the same prompt always gives the same answer. **Sampling** picks the next token randomly, weighted by how likely each one is, so answers vary.
- **bf16 weights on a V100:** Qwen3's files store the weights in bf16, which the V100 cannot calculate with. Loading with `dtype=torch.float16` converts them to fp16. Both use 2 bytes, so the memory needed stays the same.

## 7. Using several GPUs

When a model does not fit on one GPU, you split it:

- **Tensor parallelism:** cut each layer's matrices into pieces, one piece per GPU. The GPUs swap results after every layer, so they need a very fast connection like **NVLink** (a direct cable link between NVIDIA GPUs, much faster than the normal connection).
- **Pipeline parallelism:** put different layers on different GPUs, like an assembly line: GPU 0 does layers 1–18, GPU 1 does layers 19–36.

Our server is an NVIDIA **DGX-1**: one machine with 8 V100s and 2 CPUs. GPUs 0–3 are linked by NVLink and attached to one CPU; GPUs 4–7 to the other. Each CPU has its own nearby memory and devices; this layout is called **NUMA** (non-uniform memory access: some memory is "near", some "far"). Keep one model inside one group of four.

**Choosing GPUs:** `CUDA_VISIBLE_DEVICES` is an **environment variable** (a setting you give a program when you start it). `CUDA_VISIBLE_DEVICES=0` makes a program see only GPU 0. `CUDA_VISIBLE_DEVICES=4,5` makes it see only GPUs 4 and 5, which the program then calls 0 and 1. It does not turn any GPU off. It is the standard way to give each job its own GPUs on a shared server.

## 8. Reproducible environments

A project is **reproducible** if anyone can rebuild exactly the same setup on another computer. The tools:

- **Package:** ready-made code written by others, such as PyTorch. Packages often need other packages (**dependencies**), which need others again.
- **`pyproject.toml`:** the project's settings file. It lists what the project needs, with allowed version ranges, like `torch>=2.6` ("2.6 or newer").
- **Lock file (`uv.lock`):** records the exact version chosen for every package, including dependencies of dependencies. Like a recipe that says "Brand X flour, 500 g" instead of "some flour". Commit it.
- **Virtual environment (`.venv`):** a private folder of packages for this project only, so different projects cannot break each other. Never commit it: it is big, and `uv sync` can rebuild it.
- **uv:** a fast tool that handles all three. `uv sync` makes `.venv` match the lock file. `uv run` runs a command inside that environment.

**Git** is the tool that saves the history of the project. **What goes into git:** the code, `pyproject.toml` and `uv.lock`, everything needed to *rebuild* the project. **What stays out**, listed in the file **`.gitignore`**: `.venv/`, data, model weights and secrets (passwords and keys, kept in `.env`). They are too big, can be rebuilt, or must not be shared.

## Key terms

| Term | Meaning |
|---|---|
| **GPU** | Graphics card: a chip with thousands of simple cores that calculate at the same time |
| **CPU** | The computer's main processor: a few powerful cores |
| **Matrix** | A table of numbers; neural networks are mostly matrix multiplications |
| **CUDA** | NVIDIA's software that lets programs run code on its GPUs |
| **Kernel** | A small program that runs on the GPU, such as one matrix multiply |
| **Compute capability** | Version number of a GPU's features: 6.x Pascal, 7.0 Volta (V100), 7.5 Turing, 8.x Ampere (A100), 9.0 Hopper (H100) |
| **Tensor Core** | Special GPU circuit for very fast matrix multiplication in small number formats like fp16 |
| **FLOPS / TFLOPS** | Calculations (floating-point operations) per second / trillions of them |
| **Memory bandwidth** | How many bytes per second the GPU can read from its memory |
| **VRAM** | The GPU's own memory |
| **fp32 / fp16 / bf16** | Ways to store a decimal number in 4 / 2 / 2 bytes; bf16 has fp32's range but fewer digits |
| **Overflow** | A number too big for its format, which turns into "infinity" |
| **Quantization** | Storing weights in fewer bits (int8, int4) to save memory, at a small cost in quality |
| **Parameter** | One learned number in the model; "8B" = 8 billion of them |
| **Inference** | Using a trained model to get answers (as opposed to training it) |
| **KV cache** | Stored keys and values of earlier tokens, so they are not recomputed for each new token |
| **Compute-bound / memory-bound** | Slowed down by calculating / by reading memory |
| **Batching** | Handling many requests together, sharing each read of the weights |
| **Inference engine** | A program built only for running models fast (vLLM, llama.cpp) |
| **NVLink** | A fast direct connection between NVIDIA GPUs |
| **NUMA** | A layout where each CPU has its own nearby memory and devices |
| **Tensor / pipeline parallelism** | Splitting a model across GPUs by cutting each matrix / by giving each GPU different layers |
| **Package / dependency** | Ready-made code you install / a package that another package needs |
| **Lock file** | File that records the exact version of every package |
| **Virtual environment** | A private folder of packages for one project (`.venv`) |
| **uv** | A tool that installs Python and packages and keeps the lock file |
| **`sm_70`** | How CUDA names compute capability 7.0 (Volta) |
| **CUDA driver / toolkit** | Software that lets the system talk to the GPU / software that GPU code is compiled with |
| **Asynchronous execution** | Python queues GPU work and carries on without waiting for it to finish |
| **Warm-up** | An untimed first run that takes the one-time startup costs |
| **`CUDA_VISIBLE_DEVICES`** | A setting that chooses which GPUs a program can see |
| **Greedy decoding** | Always choosing the most likely next token |
| **Chat template** | The model's format for turning a list of messages into one piece of text |

## Common mistakes

- Timing GPU code without `torch.cuda.synchronize()`: you only measure how long it took to queue the work.
- Measuring without a warm-up run: the one-time startup cost makes the result look slow.
- Forgetting the KV cache when working out how many GPUs you need.
- Mixing up GB and GiB (they differ by about 7%).
- Thinking a GPU with more TFLOPS writes tokens faster. For one user, memory bandwidth matters more.

## Read more

- NVIDIA, *Tesla V100 GPU Architecture* whitepaper: what Tensor Cores are and how they work.
- Hugging Face, *LLM inference optimization* guide in the Transformers documentation.
- Horace He, *Making Deep Learning Go Brrrr From First Principles*: compute-bound vs memory-bound, clearly explained.
- [uv documentation](https://docs.astral.sh/uv/)
