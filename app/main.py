import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.config import BOT_TOKEN
from app.database import init_db
from app.database import save_message
from app.database import get_last_messages

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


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
        "I can remember your messages using SQLite."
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

    last_messages = get_last_messages(
        user_id=user_id,
        limit=5
    )

    memory_text = "\n".join(
        f"{i + 1}. [{role}] {content}"
        for i, (role, content, created_at) in enumerate(last_messages)
    )

    await message.answer(
        "I remember your last messages:\n\n"
        f"{memory_text}"
    )


async def main():
    init_db()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())