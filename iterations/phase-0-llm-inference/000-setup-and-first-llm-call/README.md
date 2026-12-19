# Iteration 000: Setup and first LLM call

**Goal:** prepare the server so our Python code can run, check how fast its graphics cards are, and get a first answer from a language model running on our own machine.

**You will learn:** how much memory a model needs, why the way numbers are stored (fp32, fp16, bf16) matters, what a token is, and why writing text with a model is slow.

**Words you need first:**

- **LLM** (large language model): a program that has read a huge amount of text and learned to guess the next word. ChatGPT and Claude are LLMs. We use **Qwen3-8B**, a free LLM made by Alibaba that we can run on our own server.
- **GPU** (graphics processing unit, or graphics card): a chip that can do thousands of small calculations at the same time. LLMs need it because they are mostly huge amounts of multiplication. Our server has 8 GPUs, of a model called **NVIDIA Tesla V100**, each with 32 GB of its own memory.
- **CPU** (central processing unit): the computer's main processor. Good at doing a few things quickly one after another, bad at doing millions of things at once.

| Step | Time |
|---|---|
| [Quiz before](quiz-before.md) | 5 min |
| [Theory](theory.md) | 5 min |
| Build (below) | 10 min |
| [Quiz after](quiz-after.md) | 5 min |
| [Interview questions](interview-questions.md) | 5 min |

## Before you start

You need the Qwen3-8B model files in the folder `~/models/Qwen3-8B` (`~` means your home folder). They are already downloaded on the server. They take about 16 GB: mostly the model's **weights**, the 8 billion numbers it learned during training ("8B" = 8 billion).

## Build

All commands are typed in the **terminal** (the text window where you type commands to the computer).

### 1. Install the environment (2 min)

A Python project needs Python itself plus many **packages** (also called libraries: ready-made code written by other people, such as PyTorch for GPU maths). The set of exactly these things, installed for this project only, is called the **environment**.

```bash
cd ~/ai-data-agent
uv sync
```

- `cd ~/ai-data-agent` moves you into the project folder.
- **`uv`** is a tool that installs Python and packages. Think of it as an app store for Python code that also remembers exactly what it installed.
- `uv sync` makes the environment match the project's list of packages.

What `uv sync` does:

1. It reads [`pyproject.toml`](../../../pyproject.toml), the project's settings file. ("toml" is just a simple text format for settings.) Among other things, it lists which packages the project needs and which versions are OK, for example `torch>=2.6` ("PyTorch version 2.6 or newer").
2. It installs Python 3.12 and every package into a hidden folder called **`.venv`** (virtual environment: a private box of packages for this project only, so it cannot clash with other projects).
3. It writes the exact version it chose for every package into **`uv.lock`** (the lock file). Next time, on any computer, `uv sync` installs exactly those versions, so everyone gets the same result.

Now open `pyproject.toml` and find the section `[tool.uv.sources]`. It tells uv where to download **PyTorch** from. (PyTorch is the main package for doing AI maths on GPUs.) PyTorch comes in different builds for different versions of **CUDA**, NVIDIA's software that lets programs use the GPU. We force the build for **CUDA 12.6** (called `cu126`). Why: our V100 is an older GPU generation called **Volta** (released 2017), and the newer CUDA 13 builds no longer include code for it. With the wrong build, PyTorch would simply not work on our GPUs.

### 2. Check the GPUs (3 min)

```bash
uv run python scripts/check_gpu.py
```

`uv run python <file>` runs a Python file inside the project's environment, so it can use the packages we just installed.

Read [`scripts/check_gpu.py`](../../../scripts/check_gpu.py). It does two things:

1. Lists the GPUs it can see.
2. Measures their speed: it multiplies two big tables of random numbers (**matrices**, 8192 × 8192 numbers each), once with numbers stored in **fp32** and once in **fp16**, and times it.

**fp32 and fp16** are two ways of storing a number with a decimal point. fp32 uses 32 bits (4 bytes) and is very precise. fp16 uses 16 bits (2 bytes): half the memory, a bit less precise. ("fp" = floating point, the computer's way of storing decimal numbers.)

Expected result on the V100:

```
torch.float32   matmul:  13.5 TFLOPS
torch.float16   matmul:  93.1 TFLOPS
```

- `matmul` = matrix multiplication.
- **TFLOPS** = trillions of calculations per second. (FLOPS = floating-point operations per second; T = tera = trillion.) So 93.1 TFLOPS is 93 trillion multiplications and additions every second.

**Why is fp16 about 7× faster?** The V100 has special circuits called **Tensor Cores** that only multiply fp16 matrices, and they are very fast at it. fp32 maths runs on the ordinary circuits (**CUDA cores**). Half-size numbers alone would make it about 2× faster; the Tensor Cores give the rest. Since AI models are mostly matrix multiplication, this matters a lot: we will always use fp16 on this server.

### 3. Ask the LLM a question (5 min)

```bash
CUDA_VISIBLE_DEVICES=0 uv run python scripts/hello_llm.py
```

`CUDA_VISIBLE_DEVICES=0` in front of a command means "this program may only see GPU number 0". The other seven GPUs stay free for other jobs. It does not switch anything off; it only hides the other GPUs from this one program.

Read [`scripts/hello_llm.py`](../../../scripts/hello_llm.py). It:

1. **Loads the tokenizer and the model.** The **tokenizer** cuts text into **tokens** (small pieces of text, often parts of words) and turns each piece into a number, because the model only understands numbers. The model's weights are loaded onto the GPU in **fp16**. The files store them in **bf16**, another 2-byte number format, but the V100 has no circuits for bf16, so we convert to fp16 while loading.
2. **Wraps the question in the chat template.** The model was trained on conversations written in one exact format, with special markers like `<|im_start|>user` (a user's message starts here) and `<|im_end|>` (the message ends here). The **chat template** is the recipe that puts your question into that format. Without it, the model does not realise it should answer.
3. **Generates the answer**: turns the text into tokens, lets the model write up to 200 new tokens (one at a time), and turns them back into text.

Expected result:

```
Loaded in 36s, GPU memory used: 15.3 GiB
Prompt is 29 tokens
...the answer...
51 tokens in 5.7s = 8.9 tokens/s
```

The **prompt** is everything we send to the model: here our question plus the chat-template markers, 29 tokens in total.

### 4. Do the memory math (3 min)

Where does 15.3 GiB come from? Check it yourself:

> 8.2 billion parameters × 2 bytes (fp16) = 16.4 GB = 15.3 GiB

- A **parameter** (= weight) is one number the model learned. Qwen3-8B has 8.2 billion of them.
- In fp16, each number takes 2 bytes. So the weights take 8.2 billion × 2 = 16.4 billion bytes.
- **GB vs GiB:** 1 GB = 1,000,000,000 bytes, but 1 GiB = 1024 × 1024 × 1024 = 1,073,741,824 bytes (computers like powers of 2). PyTorch reports GiB. 16.4 GB ÷ 1.074 = 15.3 GiB. Same amount, different unit, like miles and kilometres.

Other formats store each number in more or fewer bytes. **int8** and **int4** are whole-number formats used to shrink models (this is called **quantization**):

| Format | Bytes per number | Qwen3-8B | A 70B model |
|---|---|---|---|
| fp32 | 4 | 33 GB | 280 GB |
| fp16 / bf16 | 2 | 16 GB | 140 GB |
| int8 | 1 | 8 GB | 70 GB |
| int4 | 0.5 | 4 GB | 35 GB |

So a 70B model in fp16 does not fit on one of our 32 GB GPUs; it would need at least 5 of them.

A real server also needs extra memory for the **KV cache**: notes the model keeps about every token it has already read, so it does not have to re-read the whole conversation for every new word. It grows with every token of every conversation.

### 5. Ask why it is slow (2 min)

To write **each** new token, the GPU has to read **all** 16 GB of weights from its memory once. How fast the GPU can read its memory is called **memory bandwidth**. The V100 reads about 900 GB per second:

> 900 GB/s ÷ 16 GB per token ≈ 56 tokens per second, the best possible speed for one request

Think of a librarian who must walk through the whole library for every single word they write. Their writing speed depends on how fast they walk, not how fast they think.

We got about 9 tokens/s. The `generate()` function from the **`transformers`** package (the standard Python package for loading and running models) is simple, not fast. In Iterations 005 and 006 we run the model with a real **inference engine** (a program built only for running models fast) and get much closer to 56.

The key idea of this iteration: **writing tokens is limited by how fast the GPU reads memory (memory bandwidth), not by how fast it calculates (compute).**

### 6. Commit

**Git** keeps the history of all changes to the project. A **commit** saves a snapshot of your changes with a message; **push** uploads it to GitHub.

```bash
git add -A
git commit -m "Iteration 000: environment, GPU check, first LLM call"
git push
```

`git add -A` selects all changed files for the snapshot. The file **`.gitignore`** lists what git should skip, such as the `.venv` folder.

## What you built

- An environment that installs the same way on any machine and works on the V100 GPUs
- A script that measures GPU speed
- A first answer from an LLM running on our own server, with its memory use and speed measured

**Next:** [Iteration 001, Tokens and generation](../001-tokens-and-generation/)
