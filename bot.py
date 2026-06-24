import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

# ───────── ТОКЕН ─────────
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

# ───────── BOT / DP ─────────
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ───────── КНОПКА ─────────
kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📩 Залишити заявку")]
    ],
    resize_keyboard=True
)

# ───────── FSM ─────────
class Form(StatesGroup):
    waiting_for_data = State()

# ───────── ТЕКСТ ВІТАННЯ ─────────
WELCOME_TEXT = (
    "⚖️ ЮРИДИЧНА КОНСУЛЬТАЦІЯ\n\n"
    "Я допоможу вам швидко передати заявку адвокату.\n\n"
    "👇 Натисніть кнопку нижче:"
)

# ───────── START ─────────
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(WELCOME_TEXT, reply_markup=kb)

# ───────── КНОПКА ─────────
@dp.message(F.text == "📩 Залишити заявку")
async def request_form(message: types.Message, state: FSMContext):

    await state.set_state(Form.waiting_for_data)

    await message.answer(
        "✍️ Напишіть ОДНИМ повідомленням:\n\n"
        "Ім’я\n"
        "Телефон\n"
        "Опис проблеми (необов’язково)"
    )

# ───────── ОБРОБКА FSM ─────────
@dp.message(Form.waiting_for_data)
async def get_application(message: types.Message, state: FSMContext):

    if not message.text:
        return

    text = message.text.split("\n")

    name = text[0] if len(text) > 0 else "-"
    phone = text[1] if len(text) > 1 else "-"
    problem = text[2] if len(text) > 2 else "не вказано"

    # ✔ відповідь користувачу
    await message.answer("✅ Дякуємо! Ваша заявка прийнята. Зателефонуємо впродовж 10 хвилин.")

    # ✔ відправка адмінy
    try:
        await bot.send_message(
            ADMIN_ID,
            f"📥 НОВА ЗАЯВКА\n\n"
            f"👤 Ім’я: {name}\n"
            f"📞 Телефон: {phone}\n"
            f"⚖️ Опис: {problem}"
        )
    except Exception as e:
        print("ADMIN SEND ERROR:", e)

    # ✔ завершення FSM
    await state.clear()

# ───────── ЗАПУСК ─────────
async def main():
    await bot.delete_webhook(drop_pending_updates=True)

    print("BOT INFO:", await bot.get_me())
    print("STARTING POLLING...")

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())