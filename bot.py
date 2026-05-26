import asyncio
import logging
import sqlite3
from datetime import datetime
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)

BOT_TOKEN = "8695651790:AAHFChDVcwKqWyB8LUMOJdSwK1kFJedGZDk"
ADMIN_ID = 7611982070

SITE_URL = "https://qhw9w.weblium.site"
INSTAGRAM_URL = "https://instagram.com/eva.ua"
BOT_LINK = "https://t.me/eva_beauty_new_bot"

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "eva_bot.db"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.HTML)
dp = Dispatcher(storage=MemoryStorage())


class LeadForm(StatesGroup):
    name = State()
    phone = State()
    request = State()


class EmailForm(StatesGroup):
    email = State()


class BroadcastForm(StatesGroup):
    text = State()


def db_connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    with db_connect() as con:
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                created_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                name TEXT,
                phone TEXT,
                request TEXT,
                created_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                email TEXT,
                created_at TEXT
            )
        """)
        con.commit()


def save_user(message: Message):
    user = message.from_user
    with db_connect() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT OR IGNORE INTO users (user_id, username, first_name, created_at) VALUES (?, ?, ?, ?)",
            (user.id, user.username or "", user.first_name or "", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        con.commit()


def save_lead(message: Message, data: dict):
    user = message.from_user
    with db_connect() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO leads (user_id, username, name, phone, request, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                user.id,
                user.username or "",
                data.get("name", ""),
                data.get("phone", ""),
                data.get("request", ""),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        con.commit()


def save_email(message: Message, email: str):
    user = message.from_user
    with db_connect() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO emails (user_id, username, email, created_at) VALUES (?, ?, ?, ?)",
            (user.id, user.username or "", email, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        con.commit()


def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🛍 Каталог"), KeyboardButton(text="🔥 Акції")],
            [KeyboardButton(text="🌐 Сайт"), KeyboardButton(text="📸 Instagram")],
            [KeyboardButton(text="📝 Залишити заявку"), KeyboardButton(text="✉️ Email-підписка")],
            [KeyboardButton(text="📍 Контакти"), KeyboardButton(text="🎁 Програма лояльності")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Оберіть дію",
    )


def quick_links():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🌐 Відкрити сайт EVA", url=SITE_URL)],
            [InlineKeyboardButton(text="📸 Instagram EVA", url=INSTAGRAM_URL)],
            [InlineKeyboardButton(text="📝 Залишити заявку", callback_data="start_lead")],
        ]
    )


def catalog_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Догляд за обличчям", url=SITE_URL)],
            [InlineKeyboardButton(text="Косметика", url=SITE_URL)],
            [InlineKeyboardButton(text="Парфуми", url=SITE_URL)],
            [InlineKeyboardButton(text="Догляд за волоссям", url=SITE_URL)],
            [InlineKeyboardButton(text="Beauty-набори", url=SITE_URL)],
        ]
    )


@dp.message(CommandStart())
async def start(message: Message):
    save_user(message)
    await message.answer(
        "<b>EVA Beauty Assistant</b> 💄\n\n"
        "Вітаємо у digital-просторі EVA.\n\n"
        "Через бота можна перейти на сайт, переглянути акції, залишити заявку, "
        "підписатися на email-розсилку та відкрити Instagram EVA.",
        reply_markup=main_menu(),
    )
    await message.answer("Швидкі переходи:", reply_markup=quick_links())


@dp.message(F.text == "🛍 Каталог")
async def catalog(message: Message):
    save_user(message)
    await message.answer(
        "🛍 <b>Каталог EVA</b>\n\n"
        "• догляд за обличчям;\n"
        "• декоративна косметика;\n"
        "• парфуми;\n"
        "• догляд за волоссям;\n"
        "• beauty-набори.\n\n"
        "Оберіть категорію або відкрийте сайт.",
        reply_markup=catalog_keyboard(),
    )


@dp.message(F.text == "🔥 Акції")
async def promo(message: Message):
    save_user(message)
    await message.answer(
        "🔥 <b>Акції EVA</b>\n\n"
        "• -20% на skincare-набори;\n"
        "• подарунки до замовлення;\n"
        "• персональні beauty-пропозиції;\n"
        "• сезонні знижки на косметику.\n\n"
        "Детальніше — на сайті EVA.",
        reply_markup=quick_links(),
    )


@dp.message(F.text == "🌐 Сайт")
async def site(message: Message):
    save_user(message)
    await message.answer("Сайт EVA:\n" + SITE_URL, reply_markup=quick_links())


@dp.message(F.text == "📸 Instagram")
async def instagram(message: Message):
    save_user(message)
    await message.answer(
        "Instagram EVA:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="📸 Відкрити Instagram", url=INSTAGRAM_URL)],
                [InlineKeyboardButton(text="🌐 Відкрити сайт", url=SITE_URL)],
            ]
        ),
    )


@dp.message(F.text == "📍 Контакти")
async def contacts(message: Message):
    save_user(message)
    await message.answer(
        "📍 <b>Контакти EVA</b>\n\n"
        f"Сайт: {SITE_URL}\n"
        f"Telegram-бот: {BOT_LINK}\n"
        f"Instagram: {INSTAGRAM_URL}\n\n"
        "Підтримка клієнтів: 09:00–21:00",
        reply_markup=quick_links(),
    )


@dp.message(F.text == "🎁 Програма лояльності")
async def loyalty(message: Message):
    save_user(message)
    await message.answer(
        "🎁 <b>Програма лояльності EVA</b>\n\n"
        "Клієнти отримують бонуси, персональні пропозиції, акції та нагадування. "
        "Для digital-проєкту програма лояльності пов’язана з email-підпискою, сайтом і Telegram-ботом.",
        reply_markup=quick_links(),
    )


@dp.message(F.text == "📝 Залишити заявку")
async def lead_start(message: Message, state: FSMContext):
    save_user(message)
    await state.set_state(LeadForm.name)
    await message.answer("Введіть ваше ім’я:", reply_markup=ReplyKeyboardRemove())


@dp.callback_query(F.data == "start_lead")
async def lead_start_callback(callback: CallbackQuery, state: FSMContext):
    await state.set_state(LeadForm.name)
    await callback.message.answer("Введіть ваше ім’я:", reply_markup=ReplyKeyboardRemove())
    await callback.answer()


@dp.message(LeadForm.name)
async def lead_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2:
        await message.answer("Введіть коректне ім’я.")
        return
    await state.update_data(name=name)
    await state.set_state(LeadForm.phone)
    await message.answer("Введіть номер телефону:")


@dp.message(LeadForm.phone)
async def lead_phone(message: Message, state: FSMContext):
    phone = message.text.strip()
    if len(phone) < 7:
        await message.answer("Введіть коректний номер телефону.")
        return
    await state.update_data(phone=phone)
    await state.set_state(LeadForm.request)
    await message.answer("Що вас цікавить? Наприклад: skincare-набір, консультація, акція, доставка.")


@dp.message(LeadForm.request)
async def lead_request(message: Message, state: FSMContext):
    await state.update_data(request=message.text.strip())
    data = await state.get_data()
    save_lead(message, data)

    admin_text = (
        "Нова заявка EVA 💄\n\n"
        f"Ім’я: {data.get('name')}\n"
        f"Телефон: {data.get('phone')}\n"
        f"Запит: {data.get('request')}\n"
        f"User ID: {message.from_user.id}\n"
        f"Username: @{message.from_user.username if message.from_user.username else 'немає'}"
    )

    await bot.send_message(ADMIN_ID, admin_text)
    await state.clear()
    await message.answer("Дякуємо 💚\nЗаявку прийнято. Адміністратор EVA зв’яжеться з вами.", reply_markup=main_menu())


@dp.message(F.text == "✉️ Email-підписка")
async def email_start(message: Message, state: FSMContext):
    save_user(message)
    await state.set_state(EmailForm.email)
    await message.answer("Введіть email для підписки на акції EVA:", reply_markup=ReplyKeyboardRemove())


@dp.message(EmailForm.email)
async def email_save(message: Message, state: FSMContext):
    email = message.text.strip()
    if "@" not in email or "." not in email:
        await message.answer("Введіть коректний email.")
        return

    save_email(message, email)
    await bot.send_message(
        ADMIN_ID,
        "Нова email-підписка EVA ✉️\n\n"
        f"Email: {email}\n"
        f"User ID: {message.from_user.id}\n"
        f"Username: @{message.from_user.username if message.from_user.username else 'немає'}",
    )
    await state.clear()
    await message.answer("Дякуємо! Ви підписані на email-розсилку EVA 💚", reply_markup=main_menu())


@dp.message(Command("admin"))
async def admin(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Ця команда доступна лише адміністратору.")
        return

    with db_connect() as con:
        cur = con.cursor()
        cur.execute("SELECT COUNT(*) FROM users")
        users = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM leads")
        leads = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM emails")
        emails = cur.fetchone()[0]

    await message.answer(
        "Адмін-панель EVA\n\n"
        f"Користувачів: {users}\n"
        f"Заявок: {leads}\n"
        f"Email-підписок: {emails}\n\n"
        "/broadcast — розсилка\n"
        "/leads — останні заявки\n"
        "/emails — email-підписки"
    )


@dp.message(Command("leads"))
async def show_leads(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Ця команда доступна лише адміністратору.")
        return

    with db_connect() as con:
        cur = con.cursor()
        cur.execute("SELECT name, phone, request, created_at FROM leads ORDER BY id DESC LIMIT 10")
        rows = cur.fetchall()

    if not rows:
        await message.answer("Заявок поки немає.")
        return

    text = "Останні заявки:\n\n"
    for name, phone, request, created_at in rows:
        text += f"{created_at}\n{name}\n{phone}\n{request}\n\n"

    await message.answer(text)


@dp.message(Command("emails"))
async def show_emails(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Ця команда доступна лише адміністратору.")
        return

    with db_connect() as con:
        cur = con.cursor()
        cur.execute("SELECT email, created_at FROM emails ORDER BY id DESC LIMIT 15")
        rows = cur.fetchall()

    if not rows:
        await message.answer("Email-підписок поки немає.")
        return

    text = "Email-підписки:\n\n"
    for email, created_at in rows:
        text += f"{created_at} — {email}\n"

    await message.answer(text)


@dp.message(Command("broadcast"))
async def broadcast_start(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        await message.answer("Ця команда доступна лише адміністратору.")
        return
    await state.set_state(BroadcastForm.text)
    await message.answer("Надішліть текст розсилки. Скасувати: /cancel", reply_markup=ReplyKeyboardRemove())


@dp.message(BroadcastForm.text)
async def broadcast_send(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    text = message.text
    with db_connect() as con:
        cur = con.cursor()
        cur.execute("SELECT user_id FROM users")
        users = [row[0] for row in cur.fetchall()]

    sent = 0
    failed = 0
    for user_id in users:
        try:
            await bot.send_message(user_id, text, reply_markup=quick_links())
            sent += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed += 1

    await state.clear()
    await message.answer(f"Розсилку завершено.\nНадіслано: {sent}\nПомилок: {failed}", reply_markup=main_menu())


@dp.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Дію скасовано.", reply_markup=main_menu())


@dp.message()
async def fallback(message: Message):
    save_user(message)
    await message.answer("Оберіть дію з меню або натисніть /start.", reply_markup=main_menu())


async def set_commands():
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Запустити бота"),
            BotCommand(command="admin", description="Адмін-панель"),
            BotCommand(command="leads", description="Останні заявки"),
            BotCommand(command="emails", description="Email-підписки"),
            BotCommand(command="broadcast", description="Розсилка"),
            BotCommand(command="cancel", description="Скасувати дію"),
        ]
    )


async def main():
    init_db()
    await set_commands()
    print("EVA Beauty bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
