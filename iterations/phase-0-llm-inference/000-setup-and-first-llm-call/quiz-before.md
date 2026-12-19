# Quiz before: Iteration 000

Answer from what you know now. Write down all 10 answers first, then check them in the Answers section at the end.

### 1. A model has 8 billion parameters stored in fp16. Roughly how much GPU memory do the weights take?

- A. 4 GB
- B. 8 GB
- C. 16 GB
- D. 32 GB

Answer: dont know

### 2. What is a token?

- A. One word, always
- B. One character, always
- C. A piece of text, often part of a word, that the model reads and writes as a single unit
- D. An API key for the model

Answer: C


### 3. What does `CUDA_VISIBLE_DEVICES=0` do?

- A. Turns off GPU 0
- B. Makes the program see only GPU 0
- C. Sets GPU 0 as the display GPU
- D. Limits the program to 0 GB of memory

Answer: dont know


### 4. Which data type has the same range as fp32 but fewer precision bits?

- A. fp16
- B. bf16
- C. int8
- D. fp64

Answer: dont know

### 5. Which part of a GPU speeds up fp16 matrix multiplication?

- A. Tensor Cores
- B. The video encoder
- C. The L2 cache
- D. NVLink

Answer: dont know

### 6. What is the main purpose of a lock file like `uv.lock`?

- A. Stops other users from editing the project
- B. Encrypts the dependencies
- C. Records the exact version of every package, so everyone installs the same thing
- D. Makes installation faster by skipping downloads


Answer: dont know


### 7. When an LLM generates text one token at a time, what usually limits the speed?

- A. CPU speed
- B. Disk speed
- C. GPU memory bandwidth
- D. Network speed

Answer: maybe C

### 8. What is a chat template?

- A. A list of polite phrases the model must use
- B. The format, with special tokens, that marks system, user and assistant turns for a chat model
- C. A web page for chatting with the model
- D. A set of example conversations used for training

Answer: dont know


### 9. "Compute capability 7.0" identifies which NVIDIA GPU generation?

- A. Pascal
- B. Volta
- C. Ampere
- D. Hopper

Answer: dont know

### 10. `generate(..., do_sample=False)` means the model:

- A. Picks the most likely next token every time (greedy decoding)
- B. Picks a random token every time
- C. Generates without using the GPU
- D. Stops after one token

Answer: dont know

---

## Answers

Check these only after you have answered every question.

**1. C.** fp16 uses 2 bytes per parameter: 8 billion × 2 bytes = 16 GB.

**2. C.** A tokenizer splits text into pieces from a fixed vocabulary. Common words are one token; rare words are split into several. One token is about ¾ of an English word on average.

**3. B.** The program sees only the GPUs listed, numbered from 0. It is the standard way to give each job its own GPUs on a shared server.

**4. B.** bf16 ("brain float") keeps fp32's 8 exponent bits, so it covers the same range of values, with only 7 mantissa bits. fp16 has 5 exponent bits, so very large or small values overflow. That is why bf16 is preferred for training on GPUs that support it.

**5. A.** Tensor Cores are units built for matrix multiplication in lower precision. The V100 was the first GPU to have them.

**6. C.** `pyproject.toml` says which versions are allowed (e.g. `torch>=2.6`). The lock file records exactly which versions were chosen, including dependencies of dependencies. Commit it.

**7. C.** For every new token, the GPU must read all the model's weights from memory but does little math with each one. So memory bandwidth sets the limit, not compute.

**8. B.** Each chat model was trained on one exact format, like `<|im_start|>user ... <|im_end|>`. If you send text in a different format, answers get worse. The tokenizer stores the template so you don't have to write it by hand.

**9. B.** Pascal is 6.x, Volta 7.0, Turing 7.5, Ampere 8.x, Hopper 9.0. Libraries list the capabilities they support, so this number tells you whether a library will run on your GPU.

**10. A.** Without sampling, the model always takes the highest-probability token, so the same prompt gives the same answer. Sampling (with temperature) adds randomness. Iteration 001 covers this.

---

**Score: ___ / 10.** Write it in the [progress table](../../README.md#progress).
