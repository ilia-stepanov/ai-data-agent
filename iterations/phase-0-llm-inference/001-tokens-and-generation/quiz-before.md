# Quiz before: Iteration 001

Answer from what you know now. Write down all 10 answers first, then check them in the Answers section at the end.

### 1. What does BPE (byte-pair encoding) do when building a tokenizer?

- A. Translates all text into English first
- B. Starts from single characters or bytes and repeatedly merges the most frequent pair into a new token
- C. Splits text on spaces only
- D. Compresses the model's weights

### 2. What are logits?

- A. The model's raw scores for each possible next token, before they become probabilities
- B. The log files the model writes
- C. The input token IDs
- D. The model's weights in log scale

### 3. What does softmax do?

- A. Picks the token with the highest score
- B. Removes negative scores
- C. Turns any list of scores into probabilities that are positive and add up to 1
- D. Sorts the tokens alphabetically

### 4. Lowering the temperature (e.g. from 1.0 to 0.2) makes the output:

- A. More random
- B. More predictable: the most likely tokens become even more likely
- C. Longer
- D. Faster to generate

### 5. What does top-p = 0.9 mean?

- A. Pick from the 90 most likely tokens
- B. Pick only tokens with a probability above 90%
- C. Pick from the smallest set of most likely tokens whose probabilities add up to 90%
- D. Generate 90% of the requested tokens

### 6. "Autoregressive" generation means:

- A. The model trains itself while it generates
- B. Each new token is predicted from the prompt plus all tokens generated so far, one at a time
- C. The model generates all tokens at the same time
- D. The model repeats the prompt back

### 7. Why do LLMs often fail to count the letters in a word like "strawberry"?

- A. They cannot count at all
- B. They see tokens (pieces like "str", "aw", "berry"), not individual letters
- C. The word is not in their training data
- D. Temperature is too high

### 8. The same sentence in English and in Arabic is usually:

- A. The same number of tokens
- B. More tokens in Arabic, because most tokenizers learned mainly from English text
- C. More tokens in English, because English words are longer
- D. Impossible to compare

### 9. What is the main job of special tokens like `<|im_end|>`?

- A. Make the text look nicer
- B. Mark structure, such as where a message ends, so the model knows when to stop
- C. Encrypt the conversation
- D. Count the tokens used

### 10. A context window of 32k means:

- A. The model can read 32,000 words
- B. The model can handle 32,000 characters
- C. The prompt plus the generated answer can be at most about 32,000 tokens
- D. The model can answer 32,000 questions

---

## Answers

Check these only after you have answered every question.

**1. B.** BPE learns its vocabulary from data: frequent pieces like " the" or "ing" become single tokens, rare words stay split into smaller pieces. Most LLMs (GPT, Llama, Qwen) use a byte-level version of it.

**2. A.** For every position, the model outputs one score per vocabulary token. Higher means more likely. They are not probabilities yet: they can be negative and do not add up to 1.

**3. C.** softmax(x)ᵢ = eˣⁱ / Σ eˣʲ. Bigger scores get exponentially more probability.

**4. B.** Temperature divides the logits before softmax. A small temperature makes the gaps between scores bigger, so the top token dominates. Temperature close to 0 behaves like greedy decoding.

**5. C.** Top-p (nucleus sampling) adapts to the situation: when the model is sure, the set may be one token; when unsure, it may be hundreds. Top-k always keeps exactly k tokens.

**6. B.** Generation is a loop: predict one token, add it to the input, predict the next. That is why the length of the answer drives the time it takes.

**7. B.** The model gets token IDs like 495, 672, 15357, not letters. It has to have learned how each token is spelled, which it often has not.

**8. B.** Tokenizers trained mostly on English text learn long English pieces. Other languages, especially ones with other scripts, are split into shorter pieces, so they cost more tokens for the same meaning.

**9. B.** Special tokens mark the boundaries of messages and roles. Generation stops when the model produces its end-of-turn token.

**10. C.** The limit is in tokens and covers input and output together. How many words that is depends on the language and the text.

---

**Score: ___ / 10.** Write it in the [progress table](../../README.md#progress).
