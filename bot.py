import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8641202693"))
PAYMENT_USERNAME = "imgai60"
PAYMENT_URL = f"https://t.me/{PAYMENT_USERNAME}"
INSTAGRAM_URL = "https://www.instagram.com/imgai60?igsh=eHI0OTdtbnUyNGJw&utm_source=qr"

SERVICES = {
    "animate": {
        "title": "🎞 Rasm jonlantirish",
        "price": "100 000 so'm",
        "desc": "Eski yoki oddiy rasmga harakat va jon baxsh etish xizmati.",
    },
    "4k": {
        "title": "🖼 Rasm sifatini oshirish (4K)",
        "price": "20 000 so'm",
        "desc": "Rasm tiniqligi va sifati oshiriladi, 4K ko'rinishga yaqinlashtiriladi.",
    },
    "brand": {
        "title": "✨ Brand yaratish",
        "price": "50 000 so'm",
        "desc": "Loyiha, sahifa yoki biznesingiz uchun brand g'oya va vizual yo'nalish.",
    },
    "music": {
        "title": "🎵 Ismingizga mos musiqa yaratish",
        "price": "50 000 so'm",
        "desc": "Ismingiz yoki g'oyangiz asosida maxsus AI musiqa tayyorlanadi.",
    },
}

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🛠 Bizning xizmatlarimiz")],
        [KeyboardButton(text="🚀 Foydalanish")],
        [KeyboardButton(text="📸 Isbotlar")],
    ],
    resize_keyboard=True,
    input_field_placeholder="Kerakli bo'limni tanlang...",
)


def usage_keyboard():
    builder = InlineKeyboardBuilder()
    for code, service in SERVICES.items():
        builder.row(
            InlineKeyboardButton(
                text=f"{service['title']} — {service['price']}",
                callback_data=f"service:{code}",
            )
        )
    return builder.as_markup()


def payment_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="💳 To'lov qilish",
            url=PAYMENT_URL,
        )
    )
    return builder.as_markup()


def proofs_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="📷 Instagram isbotlarni ko'rish",
            url=INSTAGRAM_URL,
        )
    )
    return builder.as_markup()


WELCOME_TEXT = (
    "<b>Assalomu alaykum va xush kelibsiz! 👋</b>\n\n"
    "<b>IMGAI60 aqlli bot</b> sizga zamonaviy AI xizmatlarini taqdim etadi.\n"
    "Kerakli bo'limni tanlang va xizmatdan foydalanishni boshlang. ✨"
)

SERVICES_TEXT = (
    "<b>🛠 Bizning xizmatlarimiz</b>\n\n"
    "<b>1. 🎞 Rasm jonlantirish</b> — <b>100 000 so'm</b>\n"
    "Rasmga jonli effekt beriladi.\n\n"
    "<b>2. 🖼 Rasm sifatini oshirish (4K)</b> — <b>20 000 so'm</b>\n"
    "Tiniqlik oshiriladi va sifat yaxshilanadi.\n\n"
    "<b>3. ✨ Brand yaratish</b> — <b>50 000 so'm</b>\n"
    "Brand g'oya va vizual uslub tayyorlanadi.\n\n"
    "<b>4. 🎵 Ismingizga mos musiqa yaratish</b> — <b>50 000 so'm</b>\n"
    "Maxsus AI musiqa yaratiladi."
)

USAGE_TEXT = (
    "<b>🚀 Foydalanish</b>\n\n"
    "Xizmat turini tanlang. 👇\n"
    "Tanlovingizdan keyin sizga to'lov tugmasi chiqadi."
)

PROOFS_TEXT = (
    "<b>📸 Isbotlar</b>\n\n"
    "Natijalar va ish namunalarini quyidagi Instagram sahifa orqali ko'rishingiz mumkin."
)


async def send_welcome(message: Message):
    await message.answer(WELCOME_TEXT, reply_markup=main_keyboard)


async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await send_welcome(message)


async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Bekor qilindi. Asosiy menyuga qaytdik.",
        reply_markup=main_keyboard,
    )


async def menu_handler(message: Message, state: FSMContext):
    text = message.text or ""

    if text == "🛠 Bizning xizmatlarimiz":
        await message.answer(SERVICES_TEXT, reply_markup=main_keyboard)

    elif text == "🚀 Foydalanish":
        await message.answer(USAGE_TEXT, reply_markup=usage_keyboard())

    elif text == "📸 Isbotlar":
        await message.answer(PROOFS_TEXT, reply_markup=proofs_keyboard())

    else:
        await message.answer(
            "Iltimos, menyudagi tugmalardan birini tanlang yoki /start bosing.",
            reply_markup=main_keyboard,
        )


async def choose_service(callback: CallbackQuery, bot: Bot):
    raw = callback.data or ""
    parts = raw.split(":", 1)

    if len(parts) < 2:
        await callback.answer("Xatolik yuz berdi.", show_alert=True)
        return

    service_code = parts[1]
    service = SERVICES.get(service_code)

    if not service:
        await callback.answer("Xizmat topilmadi.", show_alert=True)
        return

    user = callback.from_user
    username = f"@{user.username}" if user.username else "username yo'q"
    public_link = f"https://t.me/{user.username}" if user.username else "Mavjud emas"
    tg_link = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'

    admin_text = (
        "<b>📥 Yangi qiziqish / buyurtma tushdi</b>\n\n"
        f"<b>👤 Foydalanuvchi:</b> {user.full_name}\n"
        f"<b>🔗 Username:</b> {username}\n"
        f"<b>🆔 User ID:</b> <code>{user.id}</code>\n"
        f"<b>📎 Telegram link:</b> {tg_link}\n"
        f"<b>🌐 Public link:</b> {public_link}\n\n"
        f"<b>✅ Tanlangan xizmat:</b> {service['title']}\n"
        f"<b>💵 Narx:</b> {service['price']}"
    )

    try:
        await bot.send_message(chat_id=ADMIN_ID, text=admin_text)
    except Exception as e:
        logging.error(f"Admin ga xabar yuborilmadi: {e}")

    user_text = (
        f"<b>{service['title']}</b> tanlandi. ✅\n"
        f"<b>💵 Narx:</b> {service['price']}\n\n"
        f"{service['desc']}\n\n"
        "<b>To'lovni quyidagi foydalanuvchi bilan amalga oshiring:</b>\n"
        f"@{PAYMENT_USERNAME}\n\n"
        "Pastdagi tugmani bosib to'g'ridan-to'g'ri profilga o'ting. 👇"
    )

    await callback.message.answer(user_text, reply_markup=payment_keyboard())
    await callback.answer("Xizmat tanlandi")


async def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN topilmadi. .env faylni tekshiring.")

    logging.basicConfig(level=logging.INFO)

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    dp.message.register(cmd_start, CommandStart())
    dp.message.register(cmd_cancel, Command("cancel"))
    dp.message.register(menu_handler)
    dp.callback_query.register(choose_service, F.data.startswith("service:"))

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())