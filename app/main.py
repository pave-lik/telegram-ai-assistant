import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.config import BOT_TOKEN

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_memory = {}


@dp.message(CommandStart())
async def start_handler(message: Message):
    user_id = message.from_user.id
    user_memory[user_id] = []

    await message.answer(
        "Hello! I'm Orbit Assistant AI.\n"
        "I can remember your messages while I'm running."
    )


@dp.message(F.text)
async def text_handler(message: Message):
    user_id = message.from_user.id
    text = message.text

    if user_id not in user_memory:
        user_memory[user_id] = []

    user_memory[user_id].append(text)

    last_messages = user_memory[user_id][-5:]

    memory_text = "\n".join(
        f"{i + 1}. {msg}"
        for i, msg in enumerate(last_messages)
    )

    await message.answer(
        "I remember your last messages:\n\n"
        f"{memory_text}"
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
