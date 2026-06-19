import ollama


MODEL_NAME = "llama3.1:8b"


def generate_response(messages: list[dict]) -> str:
    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages
    )

    return response["message"]["content"]
