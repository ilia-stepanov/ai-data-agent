# Quiz after: Iteration 001

These questions are about what you just ran and saw. Write down all 10 answers first, then check them in the Answers section at the end.

### 1. "The data warehouse is ready." was 6 tokens; the same sentence in Arabic, with fewer characters, was 8. Why?

- A. Arabic is written right to left
- B. The tokenizer has fewer long Arabic pieces in its vocabulary, so it splits Arabic into smaller parts
- C. The Arabic sentence has more words
- D. Arabic needs a different model

### 2. The date "2026-12-19 12:27:33" became 19 tokens, one per character. Why did Qwen's designers split digits one by one?

- A. To save memory
- B. So numbers are always split the same way, which helps the model with arithmetic
- C. Because dates are rare in training data
- D. It is a bug

### 3. The model returned 151,936 scores, but the tokenizer has 151,669 tokens. Why the difference?

- A. The model has a different tokenizer
- B. Some tokens were deleted after training
- C. The output layer is padded to a round size that GPUs handle efficiently; the extra rows are never used
- D. The extra scores are for special tokens only

### 4. At temperature 0.2, " SQL" had 84.8% probability. At temperature 2.0 it had 0.7%. What happened?

- A. The model changed its mind
- B. Dividing the logits by 2.0 shrank the gaps between scores, so probability spread out over the whole vocabulary
- C. Temperature 2.0 removed " SQL" from the vocabulary
- D. The script has a bug

### 5. Greedy decoding gave the same text in all three runs. Why?

- A. The random seed was fixed
- B. Greedy always picks the most likely token, so there is no randomness
- C. The output was cached
- D. Three runs are too few to see a difference

### 6. At temperature 1.5 with no top-p, the model wrote nonsense in random languages. What would fix it most directly?

- A. A longer prompt
- B. More GPUs
- C. Top-p (e.g. 0.9) or top-k, to cut off the long tail of unlikely tokens
- D. A bigger max_new_tokens

### 7. With `enable_thinking=False`, the chat template ends with an empty `<think></think>`. What is it for?

- A. It is a formatting mistake
- B. It fills in the reasoning section as empty, so the model goes straight to the answer
- C. It tells the model to think silently
- D. It marks the end of the conversation

### 8. In `next_token.py` the prompt has no chat template, and one sample continued "True or False?". Why?

- A. The model was confused by the temperature
- B. Without the chat template there is no assistant turn, so the model just continues the text like a document
- C. The model always asks questions back
- D. top-p was too high

### 9. The most likely next token was " SQL", which is a language, not a database. What does this show?

- A. The model is broken
- B. The model predicts likely text, not checked facts, which is where hallucinations come from
- C. SQL is a database
- D. Temperature was too low

### 10. Why did `explore_tokens.py` not need a GPU?

- A. It used a small model
- B. Tokenization is a fast text algorithm, not a neural network
- C. It ran on the GPU automatically
- D. The tokenizer was cached

---

## Answers

Check these only after you have answered every question.

**1. B.** The vocabulary is learned from training data that is mostly English. That means more tokens, so higher cost and less context, for many languages. Worth knowing if your users write in Arabic.

**2. B.** If "2026" could be one token and "2027" two, the model would see numbers in inconsistent pieces. One digit per token makes number handling regular.

**3. C.** Matrix sizes that are multiples of 64 or 128 run faster on GPUs, so the output layer (151,936 = 128 × 1,187) is bigger than the real vocabulary. The model learns to give the unused slots very low scores.

**4. B.** The order of tokens did not change; only how spread out the probabilities are. That is all temperature does.

**5. B.** Greedy decoding is deterministic. On a GPU it can still very occasionally differ between runs, because of floating-point details, especially when requests are batched together.

**6. C.** Out of 150,000 tokens, most are wrong. At a high temperature, all those small chances add up. Top-p keeps only the plausible ones.

**7. B.** The model learned that after `</think>` comes the answer. Prefilling part of the model's reply like this is a common trick to steer it.

**8. B.** A chat model only acts like an assistant inside its chat format. With raw text it falls back to continuing whatever document the text looks like.

**9. B.** The model learned that "SQL" often appears in text like this. That is a fluent answer, not a correct one. For the agent, we will ground answers in real data with tools.

**10. B.** A tokenizer splits text using its vocabulary and merge rules. Only the model needs the GPU.

---

**Score: ___ / 10.** Write it in the [progress table](../../README.md#progress) next to your quiz-before score.
