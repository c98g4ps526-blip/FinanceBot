import asyncio
import os
import re

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
)
from dotenv import load_dotenv

from database import (
    add_transaction,
    get_balance,
    get_last_transactions,
    get_statistics,
    get_today_statistics,
    get_month_statistics,
    delete_last,
)

from categories import CATEGORIES

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="💰 Баланс"),
            KeyboardButton(text="📋 Останні"),
        ],
        [
            KeyboardButton(text="📊 Статистика"),
            KeyboardButton(text="📅 Сьогодні"),
        ],
        [
            KeyboardButton(text="📆 30 днів"),
            KeyboardButton(text="❌ Видалити"),
        ],
    ],
    resize_keyboard=True,
)


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "💰 FinanceBot 2.0\n\n"
        "Приклади:\n\n"
        "-50 бідронка\n"
        "-120 orlen\n"
        "+6500 зарплата\n\n"
        "Або використовуй кнопки нижче 👇",
        reply_markup=keyboard,
    )


@dp.message()
async def messages(message: Message):

    user_id = message.from_user.id

    text = message.text.strip().lower()

    print(text)

    buttons = {
        "💰 баланс": "баланс",
        "📋 останні": "останні",
        "📊 статистика": "статистика",
        "📅 сьогодні": "сьогодні",
        "📆 30 днів": "30",
        "❌ видалити": "видалити",
    }

    text = buttons.get(text, text)

    if text == "баланс":

        income, expense, balance = get_balance(user_id)

        await message.answer(
            f"💰 Доходи: {income:.2f} zł\n"
            f"💸 Витрати: {expense:.2f} zł\n\n"
            f"💳 Баланс: {balance:.2f} zł"
        )

        return

    if text == "останні":

        rows = get_last_transactions(user_id)

        if not rows:
            await message.answer("Записів ще немає.")
            return

        result = "📋 Останні операції\n\n"

        for t_type, shop, category, amount, created_at in rows:

            icon = "💸" if t_type == "expense" else "💰"

            result += (
                f"{icon} {amount:.2f} zł\n"
                f"🏪 {shop.title()}\n"
                f"📂 {category}\n"
                f"📅 {created_at[:16]}\n\n"
            )

        await message.answer(result)

        return   
    
    if text == "статистика":

        stats = get_statistics(user_id)

        if not stats:
            await message.answer("Немає даних.")
            return

        icons = {
            "Продукти": "🛒",
            "Паливо": "⛽",
            "Кафе": "🍔",
            "Побут": "🧴",
            "Дім": "🏠",
            "Зарплата": "💰",
            "Інше": "📦",
        }

        result = "📊 Статистика\n\n"

        total = 0

        for category, amount in stats:
            total += amount
            icon = icons.get(category, "📦")
            result += f"{icon} {category}: {amount:.2f} zł\n"

        result += f"\n💸 Разом: {total:.2f} zł"

        await message.answer(result)

        return

    if text == "сьогодні":

        stats = get_today_statistics(user_id)

        if not stats:
            await message.answer("За сьогодні витрат немає.")
            return

        result = "📅 Сьогодні\n\n"

        total = 0

        for category, amount in stats:
            total += amount
            result += f"• {category}: {amount:.2f} zł\n"

        result += f"\n💸 Разом: {total:.2f} zł"

        await message.answer(result)

        return

    if text == "30":

        stats = get_month_statistics(user_id)

        if not stats:
            await message.answer("За останні 30 днів витрат немає.")
            return

        result = "📆 Останні 30 днів\n\n"

        total = 0

        for category, amount in stats:
            total += amount
            result += f"• {category}: {amount:.2f} zł\n"

        result += f"\n💸 Разом: {total:.2f} zł"

        await message.answer(result)

        return

    if text == "видалити":

        delete_last(user_id)

        await message.answer("✅ Останній запис видалено.")

        return

    match = re.match(
        r"^([+-])(\d+(?:[.,]\d+)?)\s+(.+)$",
        text,
    )

    if not match:

        await message.answer(
            "Приклад:\n"
            "-50 бідронка\n"
            "-120 orlen\n"
            "+6500 зарплата"
        )

        return

    sign = match.group(1)
    amount = float(match.group(2).replace(",", "."))
    shop = match.group(3).strip().lower()
    aliases = {
        "бідронка": "biedronka",
        "бедронка": "biedronka",
        "бедрьонка": "biedronka",
        "бедранка": "biedronka",

        "жабка": "zabka",

        "орлен": "orlen",
        "орлєн": "orlen",

        "мак": "mcdonald",
        "макдональдс": "mcdonald",

        "росман": "rossmann",
    }

    shop = aliases.get(shop, shop)

    category = CATEGORIES.get(shop)

    if sign == "+":
        category = "Зарплата"

    if category is None:
        category = "Інше"

    if sign == "-":

        add_transaction(
    user_id,
    "expense",
    shop,
    category,
    amount,
)

        income, expense, balance = get_balance(user_id)

        await message.answer(
            f"✅ Витрата записана\n\n"
            f"💸 {amount:.2f} zł\n"
            f"🏪 {shop.title()}\n"
            f"📂 {category}\n\n"
            f"💳 Баланс: {balance:.2f} zł"
        )

        return

    add_transaction(
    user_id,
    "income",
    shop,
    category,
    amount,
)

    income, expense, balance = get_balance(user_id)

    await message.answer(
        f"✅ Дохід записано\n\n"
        f"💰 {amount:.2f} zł\n"
        f"📂 {category}\n\n"
        f"💳 Баланс: {balance:.2f} zł"
    )

    return


async def main():
    print("✅ FinanceBot 2.0 запущений...")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())