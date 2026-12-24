import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart

# Tokenni server muhitidan (Environment Variables) olamiz
BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# /start buyrug'iga javob
@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(f"Salom, {message.from_user.full_name}! Bot Render serverida muvaffaqiyatli ishlayapti!")

# Oddiy xabarlarni qaytarish (Exo)
@dp.message()
async def echo_handler(message: types.Message):
    if message.text:
        await message.answer(f"Siz yozdingiz: {message.text}")

# Render serveri "uyg'oq" ekanligini tekshirishi uchun kichik veb-sahifa
async def handle(request):
    return web.Response(text="Bot ishlayapti!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    # Render avtomatik ravishda PORT o'zgaruvchisini beradi
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    logging.basicConfig(level=logging.INFO)
    # Veb-serverni fon rejimida ishga tushiramiz
    await start_web_server()
    # Botni ishga tushiramiz
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
