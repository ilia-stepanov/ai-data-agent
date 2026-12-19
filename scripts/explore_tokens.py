"""See how the tokenizer splits text into tokens, and what a chat prompt really looks like.

Run:  uv run python scripts/explore_tokens.py
No GPU needed: the tokenizer runs on the CPU.
"""

from pathlib import Path

from transformers import AutoTokenizer

MODEL_PATH = Path.home() / "models" / "Qwen3-8B"

SAMPLES = [
    "The data warehouse is ready.",
    "مستودع البيانات جاهز.",  # Arabic: "The data warehouse is ready."
    "Хранилище данных готово.",  # Russian: the same sentence
    "SELECT avg(tip) FROM trips;",
    "strawberry",
    "2026-12-19 12:27:33",
]


def main() -> None:
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    print(f"Vocabulary size: {len(tokenizer):,} tokens\n")

    for text in SAMPLES:
        ids = tokenizer.encode(text)
        pieces = [tokenizer.decode([i]) for i in ids]
        print(f"{len(text):3} chars -> {len(ids):2} tokens  {' | '.join(pieces)}")
        print(f"{'':20}ids: {ids}")

    # A chat model never sees "messages". It sees one long string with special tokens.
    messages = [
        {"role": "system", "content": "You are a SQL expert."},
        {"role": "user", "content": "How many trips are there?"},
    ]
    prompt = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True, enable_thinking=False
    )
    print("\nWhat the model actually receives:\n")
    print(prompt)
    print(f"({len(tokenizer.encode(prompt))} tokens)")


if __name__ == "__main__":
    main()
