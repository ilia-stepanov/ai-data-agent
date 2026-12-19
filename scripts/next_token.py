"""Look inside generation: the model only ever predicts a probability for each possible next token.

Run:  CUDA_VISIBLE_DEVICES=0 uv run python scripts/next_token.py
"""

from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_PATH = Path.home() / "models" / "Qwen3-8B"
PROMPT = "The most popular database for analytics is"


def show_top_tokens(probs: torch.Tensor, tokenizer, k: int = 8) -> None:
    top = torch.topk(probs, k)
    for p, i in zip(top.values, top.indices):
        bar = "#" * int(p * 50)
        print(f"  {tokenizer.decode([i])!r:16} {p:6.1%} {bar}")


def main() -> None:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForCausalLM.from_pretrained(MODEL_PATH, dtype=torch.float16, device_map="cuda")
    inputs = tokenizer(PROMPT, return_tensors="pt").to("cuda")

    # 1. One forward pass gives a score (logit) for every token in the vocabulary.
    with torch.no_grad():
        logits = model(**inputs).logits[0, -1].float()  # scores for the token after the prompt
    print(f"Prompt: {PROMPT!r}")
    print(f"The model returns {logits.shape[0]:,} scores, one per vocabulary token.\n")

    # 2. Temperature divides the scores before softmax turns them into probabilities.
    for temperature in (0.2, 1.0, 2.0):
        probs = torch.softmax(logits / temperature, dim=-1)
        print(f"Temperature {temperature}:")
        show_top_tokens(probs, tokenizer)
        print()

    # 3. Generation repeats this step. Compare greedy decoding with sampling.
    settings = [
        ("greedy", {"do_sample": False}),
        ("temperature 0.7, top_p 0.9", {"do_sample": True, "temperature": 0.7, "top_p": 0.9}),
        ("temperature 1.5", {"do_sample": True, "temperature": 1.5, "top_p": 1.0, "top_k": 0}),
    ]
    for name, kwargs in settings:
        print(f"--- {name}, 3 runs ---")
        for _ in range(3):
            out = model.generate(**inputs, max_new_tokens=15, **kwargs)
            text = tokenizer.decode(out[0][inputs.input_ids.shape[1] :], skip_special_tokens=True)
            print(f"  {PROMPT}{text!r}")
        print()


if __name__ == "__main__":
    main()
