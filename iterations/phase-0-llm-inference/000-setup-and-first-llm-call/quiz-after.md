# Quiz after: Iteration 000

These questions are about what you just built and measured. Write down all 10 answers first, then check them in the Answers section at the end.

### 1. `pyproject.toml` (the project's settings file) tells uv (the tool that installs our packages) to download PyTorch (the main package for AI maths on GPUs) from the `cu126` index, the build made with CUDA 12.6. Why?

- A. CUDA 12.6 is the newest version
- B. CUDA 13 builds no longer include code for the V100 (compute capability 7.0)
- C. The `cu126` build is smaller to download
- D. uv cannot install PyTorch from PyPI (the normal download server for Python packages)

### 2. `check_gpu.py` times a matrix multiplication (multiplying two big tables of numbers). Why do we call `torch.cuda.synchronize()` before stopping the timer?

- A. To free GPU memory
- B. To copy the result to the CPU
- C. GPU work runs asynchronously (Python does not wait for it); without it we would time only the launch, not the work
- D. To make all 8 GPUs work together

### 3. Why does the benchmark (the speed test) run one matrix multiplication before starting the timer?

- A. To check the result is correct
- B. To warm up: the first call pays one-time costs such as loading kernels (GPU programs) and reserving memory
- C. To heat the GPU to working temperature
- D. It is not needed and could be removed

### 4. fp16 matrix multiplication reached about 93 TFLOPS (trillions of calculations per second) and fp32 about 13.5. What explains the gap?

- A. fp16 numbers are half the size, so it is exactly 2× faster
- B. fp16 runs on Tensor Cores, fp32 on ordinary CUDA cores
- C. The fp32 test used a smaller matrix
- D. The fp16 result is wrong

### 5. Qwen3-8B's weights are stored in bf16 in its files. Why do we load them as fp16?

- A. fp16 is more accurate
- B. The V100 has no bf16 hardware support
- C. bf16 files cannot be read by transformers (the Python package that loads models)
- D. fp16 uses less memory than bf16

### 6. The model used 15.3 GiB of GPU memory. Which calculation explains it?

- A. 8.2 billion parameters × 4 bytes
- B. 8.2 billion parameters × 2 bytes
- C. 36 layers × 4096 hidden size × 2 bytes
- D. 32 GiB ÷ 2 GPUs

### 7. What does `add_generation_prompt=True` do in `apply_chat_template` (the function that writes our messages in the model's chat format)?

- A. Adds a system prompt
- B. Ends the prompt with the tokens that start the assistant's turn, so the model answers instead of continuing the user's message
- C. Adds an example answer
- D. Asks the model to generate a new prompt

### 8. What does `enable_thinking=False` do for Qwen3?

- A. Makes the model answer at random
- B. Turns off the reasoning step the model would otherwise write before its answer
- C. Turns off the GPU
- D. Makes the model refuse hard questions

### 9. The V100 reads its memory at about 900 GB per second, and the model is 16 GB. What is the best possible speed for one request?

- A. About 9 tokens/s
- B. About 56 tokens/s
- C. About 900 tokens/s
- D. About 5,800 tokens/s

### 10. Which files should be committed to git (saved in the project's history)?

- A. `.venv/` (the folder with the installed packages) and the model weights
- B. `pyproject.toml` and `uv.lock`
- C. Only the Python scripts
- D. Everything in the folder

---

## Answers

Check these only after you have answered every question.

**1. B.** GPU code has to be **compiled** (translated into the GPU's machine language) separately for each GPU generation. Each PyTorch build contains compiled code for a list of generations; `check_gpu.py` prints that list, and for us it must include `sm_70`, the name for compute capability 7.0 (Volta, our V100). PyTorch builds made with CUDA 13 dropped Volta from the list, so on our GPUs they would not work at all. The CUDA 12.6 build still includes it. Like an app that stopped supporting old phones: you have to install the older version that still runs on yours.
*Why not the others:* A: CUDA 13 is newer than 12.6. C: size is not the reason; the reason is whether it runs on our GPU at all. D: uv can install from PyPI; we point it elsewhere only because we need this specific build.

**2. C.** When Python says "multiply these", the GPU work is only put in a queue, and Python moves on at once, while the GPU is still busy. This is called **asynchronous** execution. If we stopped the timer then, we would measure only how long it took to *queue* the job, almost nothing, and get an impossibly high speed. `torch.cuda.synchronize()` waits until the GPU has really finished. Like timing a pizza delivery: you stop the clock when the pizza arrives, not when you hang up the phone. Forgetting it is the most common mistake in GPU speed tests.
*Why not the others:* A: freeing memory is done differently, and has nothing to do with timing. B: the result stays on the GPU; we never copy it. D: the test uses one GPU; synchronize just waits for it.

**3. B.** The very first run is slow for reasons that have nothing to do with normal speed: the GPU programs (**kernels**) have to be loaded, memory has to be reserved, and the best method for this matrix size is chosen. Like the first time you open an app on your phone. So we run once without timing (the **warm-up**), then measure. Otherwise the result would look slower than the GPU really is.
*Why not the others:* A: the script never checks the result. C: GPUs do not need to warm up physically. D: without it, the measurement includes the one-time cost and is wrong.

**4. B.** If it were only about smaller numbers, fp16 would be about 2× faster, because there are half as many bytes to move. We saw about 7×. The rest comes from **Tensor Cores**: special circuits on the V100 that only multiply matrices in fp16, rated at 125 TFLOPS. fp32 runs on the ordinary circuits (**CUDA cores**), rated at 15.7. Real measurements reach about 75–90% of the rating: 93 of 125, 13.5 of 15.7.
*Why not the others:* A: that would give 2×, not 7×. C: both tests use the same 8192 × 8192 matrices. D: 93 is a normal result for a V100.

**5. B.** bf16 circuits arrived with the Ampere generation (A100, compute capability 8.0). Our V100 is older and cannot calculate in bf16. So we convert the weights to fp16 while loading (`dtype=torch.float16`). Both formats use 2 bytes per number, so the memory is the same. The conversion is usually safe for running a model, but because fp16's biggest number is only 65,504, a very large value can, in rare cases, overflow (become "infinity").
*Why not the others:* A: fp16 keeps slightly more digits, but that is not why; we would use bf16 if the GPU supported it. C: transformers reads bf16 files fine. D: both use 2 bytes per number.

**6. B.** Each parameter (learned number) takes 2 bytes in fp16: 8.2 × 10⁹ × 2 = 16.4 × 10⁹ bytes = 16.4 GB. PyTorch reports in **GiB**, where 1 GiB = 1024³ = 1,073,741,824 bytes instead of 1,000,000,000: 16.4 ÷ 1.074 = 15.3 GiB. Same amount, different unit, like miles and kilometres. At this point the weights are almost all the memory used; the **KV cache** (the model's saved notes about tokens it has already read) adds more as conversations get longer.
*Why not the others:* A: 4 bytes would be fp32: about 33 GB. C: that is the size of a much smaller piece of the model, a few hundred thousand bytes. D: the model runs on one GPU, and the 32 GiB is the GPU's size, not the model's.

**7. B.** The chat template writes the conversation as text with markers: `<|im_start|>user ... <|im_end|>`. `add_generation_prompt=True` adds one more line at the end: `<|im_start|>assistant`. That is like writing "Assistant:" and leaving the rest blank, so the obvious next thing is the assistant's answer. Without it, the model may keep writing as if it were still the user. Try it: change it to `False` and see what happens.
*Why not the others:* A: a system prompt (background instructions) is a separate message you add yourself. C: nothing is added except the start of the assistant's turn. D: the model answers our prompt; it does not make a new one.

**8. B.** Qwen3 can "think out loud" first: it writes its reasoning between `<think>` and `</think>`, and only then the answer. That often helps with hard questions, but costs many extra tokens, and every token takes time. For a short, fast answer we turned it off with `enable_thinking=False`. (In Iteration 001 we see how: the template adds an empty `<think></think>`, so the model skips straight to the answer.)
*Why not the others:* A: randomness is controlled by sampling settings, not this. C: the GPU is still used for everything. D: the model still answers any question, just without written reasoning first.

**9. B.** To write each token, the GPU has to read all 16 GB of weights once. If it can read 900 GB per second, it can do that at most 900 ÷ 16 ≈ 56 times per second: 56 tokens per second. We measured about 9, so the simple `generate()` function leaves a lot of speed unused. Servers get much higher totals with **batching**: answering many requests with each read of the weights, like a bus instead of a car.
*Why not the others:* A: 9 is what we *measured*, not the best possible. C: 900 is the bandwidth in GB/s, not tokens. D: 5,800 would need the model to be 100× smaller.

**10. B.** Commit everything needed to *rebuild* the project: the code, the settings file (`pyproject.toml`) and the lock file (`uv.lock`, the exact version of every package). Anyone can then run `uv sync` and get the same setup. The `.venv/` folder, data and model weights are huge and can be rebuilt or downloaded again, so the file `.gitignore` tells git to skip them. Secrets (passwords, keys) also stay out.
*Why not the others:* A: those are exactly the things to keep out: big and rebuildable. C: without `pyproject.toml` and `uv.lock`, nobody knows which packages to install. D: that would include `.venv/` and possibly secrets.

---

**Score: ___ / 10.** Write it in the [progress table](../../README.md#progress) next to your quiz-before score.
