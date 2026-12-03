import asyncio
import json
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = "9280183034:AAGpovNbq6dcnseIyL7lI6gfsR9rm0nOypg"
ADMIN_ID = 9091759735

WEBAPP_URL = "https://ВАШ_НИК.github.io/vstars/"  # Замените на вашу ссылку после включения GitHub Pages

CARD_NUMBER = "9860166653698075"
CARD_HOLDER = "YLDOSHEVA XOLISA"

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class OrderState(StatesGroup):
    wait_receipt = State()

@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🛍 Открыть VStars", web_app=WebAppInfo(url=WEBAPP_URL))]],
        resize_keyboard=True
    )
    await message.answer(
        f"Привет, <b>{message.from_user.first_name}</b> \n\n"
        "Добро пожаловать в <b>VStars</b> (<code>@vife_stars</code>)!\n"
        "Нажмите кнопку <b>«🛍 Открыть VStars»</b> внизу, чтобы выбрать Stars, Premium, Gift, NFT, PUBG UC или виртуальный номер.",
        reply_markup=kb,
        parse_mode="HTML"
    )

@dp.message(F.web_app_data)
async def handle_webapp_order(message: types.Message, state: FSMContext):
    data = json.loads(message.web_app_data.data)
    item_name = data.get("name")
    price = int(data.get("price"))
    target = data.get("target")
    
    await state.update_data(item_name=item_name, price=price, target=target)
    await state.set_state(OrderState.wait_receipt)
    
    text = (
        "🧾 <b>Счёт на оплату • VStars</b>\n\n"
        f"Товар: <b>{item_name}</b>\n"
        f"Получатель: <code>{target}</code>\n"
        f"К оплате: <b>{price:,} сум</b>\n\n"
        f"💳 Карта для перевода:\n<code>{CARD_NUMBER}</code>\n"
        f"Получатель: <b>{CARD_HOLDER}</b>\n\n"
        "📸 <i>Переведите сумму на карту и отправьте сюда скриншот или PDF-чек!</i>"
    ).replace(",", " ")
    
    await message.answer(text, parse_mode="HTML")

@dp.message(OrderState.wait_receipt, F.photo | F.document)
async def receive_receipt(message: types.Message, state: FSMContext):
    data = await state.get_data()
    item_name = data["item_name"]
    price = data["price"]
    target = data["target"]
    buyer_id = message.from_user.id
    
    await message.answer(
        "✓ <b>Чек получен!</b>\n\n"
        "Ожидайте подтверждения от <b>VStars</b>. Обычно заказ выдаётся в течение 2–5 минут.",
        parse_mode="HTML"
    )
    
    admin_caption = (
        "🔔 <b>НОВЫЙ ЗАКАЗ • VStars</b>\n\n"
        f"📦 Товар: <b>{item_name}</b>\n"
        f"👤 Кому / ID: <code>{target}</code>\n"
        f"💰 Сумма: <b>{price:,} сум</b>\n"
        f"Клиент: <a href='tg://user?id={buyer_id}'>{message.from_user.full_name}</a>"
    ).replace(",", " ")
    
    admin_kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✓ Выполнено", callback_data=f"done_{buyer_id}"),
        InlineKeyboardButton(text="✕ Отклонить", callback_data=f"rej_{buyer_id}")
    ]])
    
    if message.photo:
        await bot.send_photo(ADMIN_ID, message.photo[-1].file_id, caption=admin_caption, reply_markup=admin_kb, parse_mode="HTML")
    else:
        await bot.send_document(ADMIN_ID, message.document.file_id, caption=admin_caption, reply_markup=admin_kb, parse_mode="HTML")
    
    await state.clear()

@dp.message(OrderState.wait_receipt)
async def wrong_receipt(message: types.Message):
    await message.answer("Пожалуйста, отправьте <b>скриншот или PDF-файл</b> чека об оплате.", parse_mode="HTML")

@dp.callback_query(F.data.startswith("done_"))
async def confirm_order(callback: types.CallbackQuery):
    buyer_id = int(callback.data.split("_")[1])
    await callback.answer("Заказ выполнен ✓")
    await bot.send_message(
        buyer_id,
        "🎉 <b>Ваш заказ в VStars выполнен!</b>\n"
        "Спасибо за покупку! Чтобы заказать ещё — нажмите кнопку магазина внизу.",
        parse_mode="HTML"
    )
    await callback.message.edit_caption(caption=callback.message.caption + "\n\n✅ <b>ВЫПОЛНЕНО</b>", parse_mode="HTML")

@dp.callback_query(F.data.startswith("rej_"))
async def reject_order(callback: types.CallbackQuery):
    buyer_id = int(callback.data.split("_")[1])
    await callback.answer("Заказ отклонён")
    await bot.send_message(
        buyer_id,
        "❌ <b>Оплата не найдена.</b>\n"
        "Проверьте чек и оформите заказ заново в @vife_stars.",
        parse_mode="HTML"
    )
    await callback.message.edit_caption(caption=callback.message.caption + "\n\n❌ <b>ОТКЛОНЕНО</b>", parse_mode="HTML")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
