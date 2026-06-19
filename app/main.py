from aiogram import Bot
from aiogram import Dispatcher
from aiogram import F
from aiogram.types import Message
from aiogram.filters import CommandStart

from app.config import BOT_TOKEN

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Hello! I'm Telegram AI Assistant."
    )


@dp.message(F.text)
async def echo_handler(message: Message):
    await message.answer(
        f"You said: {message.text}"
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())