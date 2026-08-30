import ollama

from app.config import OLLAMA_MODEL


def generate_response(messages: list[dict]) -> str:
    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=messages,
    )

    return response["message"]["content"]
