# Quiz after: Iteration 000

These questions are about what you just built and measured.

### 1. Why does `pyproject.toml` install PyTorch from the `cu126` index?

- A. CUDA 12.6 is the newest version
- B. CUDA 13 builds no longer include code for the V100 (compute capability 7.0)
- C. The `cu126` build is smaller to download
- D. uv cannot install PyTorch from PyPI

### 2. In `check_gpu.py`, why do we call `torch.cuda.synchronize()` before stopping the timer?

- A. To free GPU memory
- B. To copy the result to the CPU
- C. GPU work runs asynchronously; without it we would time only the launch, not the work
- D. To make all 8 GPUs work together

### 3. Why does the benchmark run one matmul before starting the timer?

- A. To check the result is correct
- B. To warm up: the first call pays one-time costs such as loading kernels and allocating memory
- C. To heat the GPU to working temperature
- D. It is not needed and could be removed

### 4. fp16 matmul was about 93 TFLOPS and fp32 about 13.5. What explains the gap?

- A. fp16 numbers are half the size, so it is exactly 2× faster
- B. fp16 runs on Tensor Cores, fp32 on ordinary CUDA cores
- C. The fp32 test used a smaller matrix
- D. The fp16 result is wrong

### 5. Qwen3-8B's weights are stored in bf16. Why do we load them as fp16?

- A. fp16 is more accurate
- B. The V100 has no bf16 hardware support
- C. bf16 files cannot be read by transformers
- D. fp16 uses less memory than bf16

### 6. The model used 15.3 GiB. Which calculation explains it?

- A. 8.2 billion parameters × 4 bytes
- B. 8.2 billion parameters × 2 bytes
- C. 36 layers × 4096 hidden size × 2 bytes
- D. 32 GiB ÷ 2 GPUs

### 7. What does `add_generation_prompt=True` do in `apply_chat_template`?

- A. Adds a system prompt
- B. Ends the prompt with the tokens that start the assistant's turn, so the model answers instead of continuing the user's message
- C. Adds an example answer
- D. Asks the model to generate a new prompt

### 8. What does `enable_thinking=False` do for Qwen3?

- A. Makes the model answer at random
- B. Turns off the reasoning step the model would otherwise write before its answer
- C. Turns off the GPU
- D. Makes the model refuse hard questions

### 9. The V100 reads memory at about 900 GB/s and the model is 16 GB. What is the best-case speed for one request?

- A. About 9 tokens/s
- B. About 56 tokens/s
- C. About 900 tokens/s
- D. About 5,800 tokens/s

### 10. Which files should be committed to git?

- A. `.venv/` and the model weights
- B. `pyproject.toml` and `uv.lock`
- C. Only the Python scripts
- D. Everything in the folder

---

## Answers

Check these only after you have answered every question.

**1. B.** Each PyTorch build ships compiled kernels for a list of GPU architectures. `check_gpu.py` prints that list. It must include `sm_70` for the V100.

**2. C.** Python queues GPU work and moves on at once. `synchronize()` waits until the GPU has finished. Forgetting it is the most common mistake in GPU benchmarks.

**3. B.** The first call is slow for reasons that have nothing to do with steady-state speed. Always warm up before you measure.

**4. B.** Smaller numbers alone would give about 2×. The rest comes from Tensor Cores, which handle fp16 on the V100 (rated at 125 TFLOPS, vs 15.7 for fp32).

**5. B.** bf16 arrived with Ampere (A100). Both use 2 bytes, so memory is the same. Converting is usually safe for inference, but fp16's smaller range can overflow in rare cases.

**6. B.** 8.2 × 10⁹ × 2 bytes = 16.4 GB = 15.3 GiB (1 GiB = 1024³ bytes). Weights are almost all the memory at this stage; the KV cache adds more as conversations grow.

**7. B.** Without it the model may keep writing as the user. Try it: change it to `False` and see what happens.

**8. B.** Qwen3 can first write its reasoning inside `<think>` tags. That often improves hard answers, but it costs many more tokens and time. We turned it off for a short, fast answer.

**9. B.** Each token needs all 16 GB read once: 900 ÷ 16 ≈ 56 tokens/s. We measured about 9, so plain `generate()` leaves a lot of speed unused. Serving many requests at once (batching) shares each read across them, which is how servers get much higher total throughput.

**10. B.** Commit what is needed to rebuild the environment: the project config and the lock file. `.venv/`, data and model weights are large and can be rebuilt, so `.gitignore` excludes them.

---

**Score: ___ / 10.** Write it in the [progress table](../../README.md#progress) next to your quiz-before score.
