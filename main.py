import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile
from moviepy import VideoFileClip

# @BotFather dan olingan tokenni shu yerga qo'ying
BOT_TOKEN = "9013138938:AAHMcYvlXhe-ZKNEYeaeOqpdDk3oPyINegg"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Salom! Menga oddiy video yuboring, men uni dumaloq video (video note) qilib qaytaraman.\n"
        "⚠️ Video davomiyligi 60 soniyadan oshmasligi kerak."
    )


@dp.message(F.video)
async def convert_to_video_note(message: Message):
    video = message.video

    # Telegram talabi: video note 1 daqiqadan (60 soniyadan) uzun bo'lmasligi kerak
    if video.duration > 60:
        await message.answer("❌ Video 60 soniyadan uzun! Iltimos, qisqaroq video yuboring.")
        return

    status_msg = await message.answer("⏳ Video qayta ishlanmoqda, biroz kuting...")

    input_path = f"in_{video.file_unique_id}.mp4"
    output_path = f"out_{video.file_unique_id}.mp4"

    try:
        # 1. Videoni serverga yuklab olish
        file = await bot.get_file(video.file_id)
        await bot.download_file(file.file_path, input_path)

        # 2. Videoni kvadrat (1:1) formatga keltirish
        clip = VideoFileClip(input_path)
        w, h = clip.size
        min_side = min(w, h)

        # Markazdan kvadrat qilib kesish (crop)
        cropped_clip = clip.cropped(
            x_center=w / 2,
            y_center=h / 2,
            width=min_side,
            height=min_side
        )

        # Telegram uchun optimal o'lcham (480x480) ga keltirish
        final_clip = cropped_clip.resized((480, 480))

        # Yangi fayl sifatida saqlash
        final_clip.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            logger=None  # Terminalda ortiqcha yozuvlar chiqmasligi uchun
        )

        clip.close()
        final_clip.close()

        # 3. Dumaloq video (video note) qilib yuborish
        video_note = FSInputFile(output_path)
        await message.answer_video_note(video_note=video_note)
        await status_msg.delete()

    except Exception as e:
        await status_msg.edit_text(f"❌ Xatolik yuz berdi: {e}")

    finally:
        # Vaqtinchalik fayllarni o'chirib tashlash
        if os.path.exists(input_path):
            os.remove(input_path)
        if os.path.exists(output_path):
            os.remove(output_path)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
