import asyncio
import logging
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)

# ============ НАСТРОЙКИ ============
BOT_TOKEN = "9057820268:AAFs6p0GSz8ALdBQbvOfK18CrgBCgaKpqwc"
ADMIN_ID = 8136039285
STARS_CHANNEL = "@pleasestarsxd"
CARD = "2200396157161809"
WALLET = "UQAMuEENN3TqprdRLsd4LjGrnLqkm2fhDXWJ9M3C61kH_kZz"
CHANNEL_LINK = "https://t.me/+uBOG5hUm9aVhODQx"
PRICE_STARS = 100
PRICE_RUB = 300
PRICE_GRAM = 3
# ===================================

router = Router()
last_msg = {}

def main_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="⭐ Звёзды — 100 💦", callback_data="pay_stars")],[InlineKeyboardButton(text="💳 Рубли — 300₽ 🥰", callback_data="pay_rub")],[InlineKeyboardButton(text="💎 Gram — 3 ❤️", callback_data="pay_gram")],[InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")]])

def payment_kb(method):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Я оплатил 💦", callback_data=f"paid_{method}")],[InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")]])

def waiting_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")]])

def admin_kb(user_id):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Принять 💦", callback_data=f"accept_{user_id}")],[InlineKeyboardButton(text="❌ Отклонить 🥰", callback_data=f"reject_{user_id}")]])

def channel_kb():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🚀 Перейти на канал 🥰❤️", url=CHANNEL_LINK)]])

async def send_clean(bot, chat_id, user_id, text, kb, also=None):
    to_delete = set()
    if user_id in last_msg: to_delete.add(last_msg[user_id])
    if also is not None: to_delete.add(also)
    for mid in to_delete:
        try: await bot.delete_message(chat_id, mid)
        except Exception: pass
    m = await bot.send_message(chat_id, text, reply_markup=kb, parse_mode="HTML")
    last_msg[user_id] = m.message_id

@router.message(CommandStart())
async def start(m, bot):
    await send_clean(bot, m.chat.id, m.from_user.id, "Привет 💦🥰\n\nВыбери способ оплаты и получи доступ к каналу ❤️\n\n⭐ Stars — <b>100</b>\n💳 Рубли — <b>300₽</b>\n💎 Gram — <b>3</b>", main_menu_kb())

@router.callback_query(F.data.startswith("pay_"))
async def choose_method(cb, bot):
    method = cb.data.split("_", 1)[1]
    if method == "stars": text = "⭐ <b>Оплата звёздами</b> 💦\n\nОтправь <b>100 звёзд</b> на канал @pleasestarsxd\nна <b>последний пост</b> 🥰\n\nПосле оплаты нажми кнопку ниже ❤️"
    elif method == "rub": text = "💳 <b>Оплата рублями</b> 🥰\n\nПереведи <b>300₽</b> на карту:\n<code>2200396157161809</code>\n\nПосле оплаты нажми кнопку ниже 💦"
    elif method == "gram": text = "💎 <b>Оплата Gram</b> ❤️\n\nОтправь <b>3 Gram</b> на кошелёк:\n<code>UQAMuEENN3TqprdRLsd4LjGrnLqkm2fhDXWJ9M3C61kH_kZz</code>\n\nПосле оплаты нажми кнопку ниже 🥰"
    else: await cb.answer("Неизвестный метод ❌"); return
    await cb.answer()
    await send_clean(bot, cb.message.chat.id, cb.from_user.id, text, payment_kb(method), also=cb.message.message_id)

@router.callback_query(F.data.startswith("paid_"))
async def paid(cb, bot):
    method = cb.data.split("_", 1)[1]
    labels = {"stars": "⭐ Stars (100)", "rub": "💳 Рубли (300₽)", "gram": "💎 Gram (3)"}
    u = cb.from_user
    admin_text = f"🔔 <b>Новая заявка на оплату</b> 💦\n\n👤 {u.full_name}\n🆔 <code>{u.id}</code>\n🔗 @{u.username if u.username else '—'}\n💰 {labels.get(method, method)}\n\nПроверь поступление 🥰"
    try: await bot.send_message(ADMIN_ID, admin_text, reply_markup=admin_kb(u.id), parse_mode="HTML")
    except Exception as e: logging.error(f"Ошибка: {e}")
    await cb.answer("Заявка отправлена 🥰")
    await send_clean(bot, cb.message.chat.id, u.id, "✅ Заявка отправлена!\n\nОжидай подтверждения от админа 💦🥰", waiting_kb(), also=cb.message.message_id)

@router.callback_query(F.data.startswith("accept_"))
async def accept(cb, bot):
    if cb.from_user.id != ADMIN_ID: return await cb.answer("⛔ Нет доступа")
    uid = int(cb.data.split("_", 1)[1])
    try: await bot.send_message(uid, "🎉 <b>Оплата подтверждена!</b> 🥰💦\n\nДержи доступ к каналу ❤️", reply_markup=channel_kb(), parse_mode="HTML")
    except Exception as e: logging.error(f"Ошибка: {e}")
    await cb.message.edit_text((cb.message.html_text or cb.message.text or "") + "\n\n✅ <b>Принято</b> 💦", parse_mode="HTML")
    await cb.answer("Успешно 🥰")

@router.callback_query(F.data.startswith("reject_"))
async def reject(cb, bot):
    if cb.from_user.id != ADMIN_ID: return await cb.answer("⛔ Нет доступа")
    uid = int(cb.data.split("_", 1)[1])
    try: await bot.send_message(uid, "❌ <b>Оплата не подтверждена</b> 🥰\n\nПроверь платёж и попробуй снова 💦", reply_markup=main_menu_kb(), parse_mode="HTML")
    except Exception as e: logging.error(f"Ошибка: {e}")
    await cb.message.edit_text((cb.message.html_text or cb.message.text or "") + "\n\n❌ <b>Отклонено</b>", parse_mode="HTML")
    await cb.answer("Отклонено ❌")

@router.callback_query(F.data == "cancel")
async def cancel(cb, bot):
    await cb.answer("Отменено ❌")
    await send_clean(bot, cb.message.chat.id, cb.from_user.id, "❌ Действие отменено.\n\nВыбери способ оплаты 💦🥰", main_menu_kb(), also=cb.message.message_id)

@router.message()
async def fallback(m, bot):
    await send_clean(bot, m.chat.id, m.from_user.id, "Я тебя не понял 🥰\nНапиши /start 💦", main_menu_kb())

async def main():
    # Подключение БЕЗ прокси (напрямую через VPN)
    bot = Bot(token=BOT_TOKEN)
    
    dp = Dispatcher()
    dp.include_router(router)
    print("Бот запущен без прокси (через VPN) 💦🥰")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
