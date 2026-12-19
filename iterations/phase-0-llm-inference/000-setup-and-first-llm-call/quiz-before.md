# Quiz before: Iteration 000

Answer from what you know now. Write down all 10 answers first, then check them in the Answers section at the end. Guessing is fine: the point is to see what you already know.

A few words used below: an **LLM** (large language model) is a program that learned from lots of text to guess the next word, like ChatGPT. A **GPU** is a graphics card, the chip that runs the model. A **parameter** is one of the numbers the model learned during training.

### 1. A model has 8 billion parameters stored in fp16 (a format that uses 2 bytes for each number). Roughly how much GPU memory do the weights (all the parameters together) take?

- A. 4 GB
- B. 8 GB
- C. 16 GB
- D. 32 GB

Answer: dont know

### 2. What is a token?

- A. One word, always
- B. One character, always
- C. A piece of text, often part of a word, that the model reads and writes as a single unit
- D. An API key (a password for using an online service) for the model

Answer: C


### 3. What does `CUDA_VISIBLE_DEVICES=0` do when you put it in front of a command? (CUDA is NVIDIA's software for using its GPUs; our server has 8 GPUs, numbered 0 to 7.)

- A. Turns off GPU 0
- B. Makes the program see only GPU 0
- C. Sets GPU 0 as the display GPU
- D. Limits the program to 0 GB of memory

Answer: dont know


### 4. Computers store decimal numbers in formats such as fp32 (4 bytes per number). Which format has the same range as fp32 (can hold numbers just as big) but keeps fewer digits?

- A. fp16
- B. bf16
- C. int8
- D. fp64

Answer: dont know

### 5. Which part of a GPU speeds up fp16 matrix multiplication? (A matrix is a table of numbers; AI models are mostly multiplications of such tables.)

- A. Tensor Cores
- B. The video encoder
- C. The L2 cache
- D. NVLink

Answer: dont know

### 6. A Python project lists the packages (ready-made code libraries) it needs. What is the main purpose of a lock file like `uv.lock`?

- A. Stops other users from editing the project
- B. Encrypts the dependencies
- C. Records the exact version of every package, so everyone installs the same thing
- D. Makes installation faster by skipping downloads


Answer: dont know


### 7. When an LLM generates (writes) text one token at a time, what usually limits the speed?

- A. CPU speed (the computer's main processor)
- B. Disk speed
- C. GPU memory bandwidth (how fast the GPU can read from its own memory)
- D. Network speed

Answer: maybe C

### 8. What is a chat template?

- A. A list of polite phrases the model must use
- B. The format, with special tokens, that marks system, user and assistant turns for a chat model
- C. A web page for chatting with the model
- D. A set of example conversations used for training

Answer: dont know


### 9. "Compute capability" is the version number of a GPU's set of features. "Compute capability 7.0" identifies which NVIDIA GPU generation?

- A. Pascal
- B. Volta
- C. Ampere
- D. Hopper

Answer: dont know

### 10. `generate(..., do_sample=False)` tells the model how to pick each next token. It means the model:

- A. Picks the most likely next token every time (greedy decoding)
- B. Picks a random token every time
- C. Generates without using the GPU
- D. Stops after one token

Answer: dont know

---

## Answers

Check these only after you have answered every question.

**1. C.** Every parameter is one number. fp16 stores each number in 2 bytes. So 8 billion numbers × 2 bytes = 16 billion bytes = 16 GB. It is like asking how much space 8 billion two-letter words take: just multiply. The same model would take 32 GB in fp32 (4 bytes per number) and only 4 GB in int4 (half a byte per number).
*Why not the others:* A: 4 GB would be half a byte per number (int4). B: 8 GB would be 1 byte per number (int8). D: 32 GB would be 4 bytes per number (fp32).

**2. C.** A **tokenizer** (the program that prepares text for the model) cuts text into pieces from a fixed dictionary of about 150,000 entries. Common words are one piece (" the", " data"); rare words are cut into several ("strawberry" → `str | aw | berry`). Each piece is a token, and the model sees it as one number. On average, one token is about ¾ of an English word, so 100 words ≈ 130 tokens.
*Why not the others:* A: long or rare words are split into several tokens. B: only some tokens are single characters, such as digits. D: an API key is a password for an online service, nothing to do with tokens in this sense.

**3. B.** It is a setting you give a program when you start it: "you may only see GPU 0". The program then thinks the machine has one GPU. The other seven keep running and stay free for other jobs. On a shared server, this is the standard way to give each job its own GPUs. With `CUDA_VISIBLE_DEVICES=4,5` the program would see only GPUs 4 and 5, and call them 0 and 1.
*Why not the others:* A: nothing is turned off; GPU 0 is the one being *used*. C: our server has no screen; "display GPU" is not what this does. D: the number is a GPU's number, not an amount of memory.

**4. B.** A decimal number in a computer is stored like scientific notation (1.25 × 2³): an **exponent** (the power, which decides how big a number can be) and a **mantissa** (the digits, which decide precision). **bf16** ("brain float", invented by Google Brain) keeps fp32's 8 exponent bits, so it can hold numbers just as big, but only 7 bits of digits, about 2–3 decimal digits. fp16 has only 5 exponent bits, so its biggest number is 65,504; anything bigger "overflows" into infinity, like an odometer that cannot go past 99,999. That is why bf16 is preferred for training on GPUs that support it. (Our V100 does not.)
*Why not the others:* A: fp16 has a much smaller range (max 65,504). C: int8 stores only whole numbers from −128 to 127. D: fp64 has a *bigger* range and *more* digits than fp32.

**5. A.** **Tensor Cores** are special circuits inside the GPU built only for multiplying matrices in small number formats like fp16. On our V100 they make fp16 about 7× faster than fp32 (we measured 93 vs 13.5 TFLOPS, trillions of calculations per second). The V100 was the first GPU to have them.
*Why not the others:* B: the video encoder compresses video, for example for streaming. C: the L2 cache is a small fast memory that helps all operations a bit, not fp16 specifically. D: NVLink is a fast cable link *between* GPUs, not a calculating unit.

**6. C.** `pyproject.toml` (the project's settings file) says which versions are allowed, for example `torch>=2.6` ("2.6 or newer"). That is a range: today you might get 2.14, next year 3.0. The lock file records exactly which version was chosen for every package, including **dependencies of dependencies** (packages that your packages need). Like a recipe that says "Brand X flour, 500 g" instead of "some flour". Then everyone who installs the project gets exactly the same thing, and "it works on my machine" problems disappear. Commit it to git.
*Why not the others:* A: "lock" here means fixing versions, not locking people out. B: nothing is encrypted; the lock file is plain text you can read. D: it does not skip downloads (although knowing exact versions can make installing a bit quicker).

**7. C.** To write each new token, the GPU must read **all** the model's weights (16 GB for our model) from its memory, but does only a little maths with each number. So the slow part is reading, not calculating. Our V100 reads about 900 GB per second: 900 ÷ 16 ≈ 56 tokens per second at most. Like a librarian who has to walk through the whole library for every word they write: walking speed decides the writing speed.
*Why not the others:* A: the CPU only prepares the work; the model runs on the GPU. B: the disk is used once, to load the model; after that everything is in GPU memory. D: our model runs on the same machine, so there is no network in between.

**8. B.** A chat model was trained on conversations written in one exact format, with **special tokens** (markers that are not real text) showing who speaks: `<|im_start|>user` ... `<|im_end|>`. The roles are **system** (background instructions from the developer), **user** (the person) and **assistant** (the model). The chat template is the recipe that writes a list of messages in that format. If you use a different format, answers get worse. The tokenizer stores the template, so you do not have to write it by hand.
*Why not the others:* A: politeness is something the model learned, not a template. C: that would be a chat app, not a template. D: training data is the examples the model learned from; the template is only the format.

**9. B.** Each NVIDIA GPU generation has a name and a number: Pascal is 6.x, **Volta is 7.0** (our V100), Turing 7.5, Ampere 8.x (A100), Hopper 9.0 (H100). GPU code is compiled (translated into machine language) for a list of these numbers. If your GPU's number is not on a library's list, that library will not run on your GPU. That is exactly why we had to choose a PyTorch build that still supports 7.0.
*Why not the others:* A: Pascal is 6.x (for example the P100). C: Ampere is 8.x (A100). D: Hopper is 9.0 (H100).

**10. A.** For each next token, the model gives every possible token a score. `do_sample=False` means: no dice roll, always take the token with the highest score. This is called **greedy decoding**. Because there is no randomness, the same prompt always gives the same answer. With **sampling** (`do_sample=True`), the model picks randomly, weighted by the scores, so answers vary. Iteration 001 covers this in detail.
*Why not the others:* B: that is closer to sampling, which this setting turns *off*. C: where the model runs is set when you load it, not here. D: the length is set by `max_new_tokens`.

---

**Score: ___ / 10.** Write it in the [progress table](../../README.md#progress).
