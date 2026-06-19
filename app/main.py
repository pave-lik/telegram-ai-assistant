import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from pathlib import Path
from app.pdf_loader import save_pdf_as_text

from app.config import BOT_TOKEN
from app.database import init_db
from app.database import save_message
from app.database import get_last_messages
from app.llm import generate_response
from app.rag import get_sources
from app.rag import add_note
from app.vector_store import rebuild_vector_store
from app.vector_store import build_semantic_context
from dotenv import load_dotenv

load_dotenv()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


SYSTEM_PROMPT = (
    "You are Orbit Assistant AI, a helpful AI assistant. "
    "Answer clearly and practically. "
    "Use provided knowledge context when it is relevant. "
    "If the knowledge context does not contain the answer, say that directly."
)


@dp.message(CommandStart())
async def start_handler(message: Message):
    user_id = message.from_user.id

    save_message(
        user_id=user_id,
        role="system",
        content="User started the bot"
    )

    await message.answer(
        "Hello! I'm Orbit Assistant AI.\n"
        "I can remember context and answer using a local LLM + knowledge base."
    )


@dp.message(F.text.startswith("/add_note"))
async def add_note_handler(message: Message):
    text = message.text

    parts = text.split(maxsplit=2)

    if len(parts) < 3:
        await message.answer(
            "Usage:\n"
            "/add_note filename note text"
        )
        return

    _, filename, content = parts

    saved_file = add_note(
        filename=filename,
        content=content
    )

    await message.answer(
        f"Note saved to knowledge base: {saved_file}"
    )


@dp.message(F.text == "/sources")
async def sources_handler(message: Message):

    files = get_sources()

    if not files:
        await message.answer(
            "Knowledge base is empty."
        )
        return

    text = "Knowledge Base:\n\n"

    for file in files:
        text += f"- {file}\n"

    await message.answer(text)


@dp.message(F.text == "/reindex")
async def reindex_handler(message: Message):
    await message.answer("Rebuilding vector index...")

    try:
        count = rebuild_vector_store()
    except Exception as e:
        await message.answer(
            f"Reindex error: {e}"
        )
        return

    await message.answer(
        f"Vector index rebuilt. Documents indexed: {count}"
    )


@dp.message(F.document)
async def document_handler(message: Message):
    document = message.document

    if not document.file_name.lower().endswith(".pdf"):
        await message.answer(
            "Please upload a PDF file."
        )
        return

    file = await bot.get_file(document.file_id)

    temp_path = Path("knowledge") / document.file_name

    await bot.download_file(
        file.file_path,
        destination=temp_path
    )

    try:
        saved_txt = save_pdf_as_text(temp_path)
    except Exception as e:
        await message.answer(
            f"PDF processing error: {e}"
        )
        return

    await message.answer(
        f"PDF added to knowledge base: {saved_txt}"
    )


@dp.message(F.text)
async def text_handler(message: Message):
    user_id = message.from_user.id
    text = message.text

    save_message(
        user_id=user_id,
        role="user",
        content=text
    )

    knowledge_context = build_semantic_context(text)

    last_messages = get_last_messages(
        user_id=user_id,
        limit=8
    )

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    if knowledge_context:
        messages.append({
            "role": "system",
            "content": (
                "Knowledge context:\n"
                f"{knowledge_context}"
            )
        })

    for role, content, created_at in last_messages:
        if role in ["user", "assistant"]:
            messages.append({
                "role": role,
                "content": content
            })

    await message.answer("Thinking...")

    try:
        ai_answer = generate_response(messages)
    except Exception as e:
        ai_answer = f"LLM error: {e}"

    save_message(
        user_id=user_id,
        role="assistant",
        content=ai_answer
    )

    await message.answer(ai_answer)


async def main():
    init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())