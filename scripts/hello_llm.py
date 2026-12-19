"""Load a local LLM onto one GPU and ask it a question.

Run:  CUDA_VISIBLE_DEVICES=0 uv run python scripts/hello_llm.py
"""

import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_PATH = Path.home() / "models" / "Qwen3-8B"
QUESTION = "In two sentences: what is the difference between a data warehouse and a data lake?"


def main() -> None:
    start = time.perf_counter()
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    # The weights are stored in bf16, but V100 has no bf16 support, so we load them as fp16.
    model = AutoModelForCausalLM.from_pretrained(MODEL_PATH, dtype=torch.float16, device_map="cuda")
    print(
        f"Loaded in {time.perf_counter() - start:.1f}s, "
        f"GPU memory used: {torch.cuda.memory_allocated() / 1024**3:.1f} GiB"
    )

    # A chat model expects its own chat format; the tokenizer knows how to build it.
    messages = [{"role": "user", "content": QUESTION}]
    prompt = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
    )
    inputs = tokenizer(prompt, return_tensors="pt").to("cuda")
    print(f"Prompt is {inputs.input_ids.shape[1]} tokens")

    start = time.perf_counter()
    output = model.generate(**inputs, max_new_tokens=200, do_sample=False)
    seconds = time.perf_counter() - start

    new_tokens = output[0][inputs.input_ids.shape[1] :]
    print("\n" + tokenizer.decode(new_tokens, skip_special_tokens=True) + "\n")
    print(f"{len(new_tokens)} tokens in {seconds:.1f}s = {len(new_tokens) / seconds:.1f} tokens/s")


if __name__ == "__main__":
    main()
