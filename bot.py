import asyncio
import json
import logging
import os
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)

# ============ НАСТРОЙКИ ============
BOT_TOKEN = "9057820268:AAFs6p0GSz8ALdBQbvOfK18CrgBCgaKpqwc"
ADMIN_ID = 8136039285
STARS_CHANNEL = "@pleasestarsxd"
CARD = "2200396157161809"
WALLET = "UQAMuEENN3TqprdRLsd4LjGrnLqkm2fhDXWJ9M3C61kH_kZz"

CHANNEL_LINKS = {
    1: "https://t.me/+uBOG5hUm9aVhODQx",
    2: "https://t.me/+LEVEL2_LINK_HERE",
    3: "https://t.me/+LEVEL3_LINK_HERE",
}

# Цены по уровням. trial — пробник (без Gram, если не добавишь ключ "gram")
PRICES = {
    1: {"stars": 100, "rub": 300, "gram": 3},
    2: {"stars": 200, "rub": 450, "gram": 5},
    3: {"stars": 350, "rub": 600, "gram": 7},
    "trial": {"stars": 35, "rub": 50},
}

LEVEL_NAMES = {1: "LVL 1", 2: "LVL 2", 3: "LVL 3", "trial": "Пробник"}

TRIAL_PHOTOS_FILE = "trial_photos.json"
TRIAL_COUNT = 3
# ===================================

router = Router()
last_msg = {}

# Состояние загрузки пробника админом: {"step": 1..3} или None
trial_upload = {"step": None}
# file_id фото пробника (список)
trial_photos = []


def load_trial_photos():
    global trial_photos
    if os.path.exists(TRIAL_PHOTOS_FILE):
        try:
            with open(TRIAL_PHOTOS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                trial_photos = data
        except Exception as e:
            logging.error(f"Ошибка загрузки пробника: {e}")


def save_trial_photos():
    try:
        with open(TRIAL_PHOTOS_FILE, "w", encoding="utf-8") as f:
            json.dump(trial_photos, f, ensure_ascii=False)
    except Exception as e:
        logging.error(f"Ошибка сохранения пробника: {e}")


def levels_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎁 Пробник — 35⭐ / 50₽", callback_data="lvl_trial")],
        [InlineKeyboardButton(text="🔓 Приватка LVL 1 — 100⭐ / 300₽", callback_data="lvl_1")],
        [InlineKeyboardButton(text="🔓 Приватка LVL 2 — 200⭐ / 450₽", callback_data="lvl_2")],
        [InlineKeyboardButton(text="🔓 Приватка LVL 3 — 350⭐ / 600₽", callback_data="lvl_3")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
    ])


def main_menu_kb(level):
    p = PRICES[level]
    rows = []
    rows.append([InlineKeyboardButton(text=f"⭐ Звёзды — {p['stars']} 💦", callback_data=f"pay_{level}_stars")])
    rows.append([InlineKeyboardButton(text=f"💳 Рубли — {p['rub']}₽ 🥰", callback_data=f"pay_{level}_rub")])
    if "gram" in p:
        rows.append([InlineKeyboardButton(text=f"💎 Gram — {p['gram']} ❤️", callback_data=f"pay_{level}_gram")])
    rows.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="back_levels")])
    rows.append([InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def payment_kb(level, method):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Я оплатил 💦", callback_data=f"paid_{level}_{method}")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
    ])


def waiting_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")],
    ])


def admin_kb(user_id, level):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Принять 💦", callback_data=f"accept_{level}_{user_id}")],
        [InlineKeyboardButton(text="❌ Отклонить 🥰", callback_data=f"reject_{user_id}")],
    ])


def channel_kb(level):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"🚀 Перейти в канал {LEVEL_NAMES[level]} 🥰❤️",
            url=CHANNEL_LINKS[level],
        )],
    ])


def parse_level(raw):
    if raw == "trial":
        return "trial"
    try:
        lv = int(raw)
        if lv in PRICES:
            return lv
    except ValueError:
        pass
    return None


async def send_clean(bot, chat_id, user_id, text, kb, also=None):
    to_delete = set()
    if user_id in last_msg:
        to_delete.add(last_msg[user_id])
    if also is not None:
        to_delete.add(also)
    for mid in to_delete:
        try:
            await bot.delete_message(chat_id, mid)
        except Exception:
            pass
    m = await bot.send_message(chat_id, text, reply_markup=kb, parse_mode="HTML")
    last_msg[user_id] = m.message_id


@router.message(CommandStart())
async def start(m, bot):
    await send_clean(
        bot, m.chat.id, m.from_user.id,
        "Привет 💦🥰\n\nВыбери уровень приватки ❤️\n\n"
        "🎁 <b>Пробник</b> — 35⭐ / 50₽\n"
        "🔓 <b>LVL 1</b> — 100⭐ / 300₽\n"
        "🔓 <b>LVL 2</b> — 200⭐ / 450₽\n"
        "🔓 <b>LVL 3</b> — 350⭐ / 600₽\n\n"
        "После выбора уровня — выбери способ оплаты 💦",
        levels_kb(),
    )


@router.message(Command("add_trial"))
async def add_trial_cmd(m, bot):
    if m.from_user.id != ADMIN_ID:
        return
    trial_upload["step"] = 1
    await bot.send_message(
        ADMIN_ID,
        "📸 <b>Загрузка пробника</b>\n\n"
        f"Пришли фото <b>1 из {TRIAL_COUNT}</b> 💦\n\n"
        "Отмена: /cancel_trial",
        parse_mode="HTML",
    )


@router.message(Command("cancel_trial"))
async def cancel_trial_cmd(m, bot):
    if m.from_user.id != ADMIN_ID:
        return
    trial_upload["step"] = None
    await bot.send_message(ADMIN_ID, "❌ Загрузка пробника отменена")


# Обработка фото при загрузке пробника (только админ)
@router.message(F.photo, F.from_user.id == ADMIN_ID)
async def trial_photo_handler(m, bot):
    if trial_upload["step"] is None:
        return  # не в режиме загрузки — пропускаем (fallback ниже)
    step = trial_upload["step"]
    file_id = m.photo[-1].file_id

    if step == 1:
        trial_photos.clear()
    trial_photos.append(file_id)
    save_trial_photos()

    if step < TRIAL_COUNT:
        trial_upload["step"] = step + 1
        await bot.send_message(
            ADMIN_ID,
            f"✅ Фото {step} сохранено.\n\n"
            f"Пришли фото <b>{step + 1} из {TRIAL_COUNT}</b> 💦",
            parse_mode="HTML",
        )
    else:
        trial_upload["step"] = None
        await bot.send_message(
            ADMIN_ID,
            f"🎉 Готово! Пробник загружен ({TRIAL_COUNT} фото) 🥰",
        )


@router.callback_query(F.data.startswith("lvl_"))
async def choose_level(cb, bot):
    level = parse_level(cb.data.split("_", 1)[1])
    if level is None:
        await cb.answer("Неизвестный уровень ❌")
        return
    p = PRICES[level]
    text = (
        f"🔓 <b>Приватка {LEVEL_NAMES[level]}</b> 💦\n\n"
        f"⭐ Stars — <b>{p['stars']}</b>\n"
        f"💳 Рубли — <b>{p['rub']}₽</b>\n"
    )
    if "gram" in p:
        text += f"💎 Gram — <b>{p['gram']}</b>\n"
    text += "\nВыбери способ оплаты ❤️"
    await cb.answer()
    await send_clean(
        bot, cb.message.chat.id, cb.from_user.id,
        text, main_menu_kb(level),
        also=cb.message.message_id,
    )


@router.callback_query(F.data == "back_levels")
async def back_levels(cb, bot):
    await cb.answer()
    await send_clean(
        bot, cb.message.chat.id, cb.from_user.id,
        "Выбери уровень приватки ❤️\n\n"
        "🎁 <b>Пробник</b> — 35⭐ / 50₽\n"
        "🔓 <b>LVL 1</b> — 100⭐ / 300₽\n"
        "🔓 <b>LVL 2</b> — 200⭐ / 450₽\n"
        "🔓 <b>LVL 3</b> — 350⭐ / 600₽",
        levels_kb(),
        also=cb.message.message_id,
    )


@router.callback_query(F.data.startswith("pay_"))
async def choose_method(cb, bot):
    parts = cb.data.split("_")
    if len(parts) != 3:
        await cb.answer("Ошибка ❌")
        return
    level = parse_level(parts[1])
    method = parts[2]
    if level is None:
        await cb.answer("Ошибка ❌")
        return
    p = PRICES[level]

    if method == "stars":
        text = (
            f"⭐ <b>Оплата звёздами — {LEVEL_NAMES[level]}</b> 💦\n\n"
            f"Отправь <b>{p['stars']} звёзд</b> на канал {STARS_CHANNEL}\n"
            "на <b>последний пост</b> 🥰\n\n"
            "После оплаты нажми кнопку ниже ❤️"
        )
    elif method == "rub":
        text = (
            f"💳 <b>Оплата рублями — {LEVEL_NAMES[level]}</b> 🥰\n\n"
            f"Переведи <b>{p['rub']}₽</b> на карту:\n"
            f"<code>{CARD}</code>\n\n"
            "После оплаты нажми кнопку ниже 💦"
        )
    elif method == "gram":
        if "gram" not in p:
            await cb.answer("Gram недоступен для этого товара ❌")
            return
        text = (
            f"💎 <b>Оплата Gram — {LEVEL_NAMES[level]}</b> ❤️\n\n"
            f"Отправь <b>{p['gram']} Gram</b> на кошелёк:\n"
            f"<code>{WALLET}</code>\n\n"
            "После оплаты нажми кнопку ниже 🥰"
        )
    else:
        await cb.answer("Неизвестный метод ❌")
        return

    await cb.answer()
    await send_clean(
        bot, cb.message.chat.id, cb.from_user.id,
        text, payment_kb(level, method),
        also=cb.message.message_id,
    )


@router.callback_query(F.data.startswith("paid_"))
async def paid(cb, bot):
    parts = cb.data.split("_")
    if len(parts) != 3:
        await cb.answer("Ошибка ❌")
        return
    level = parse_level(parts[1])
    method = parts[2]
    if level is None:
        await cb.answer("Ошибка ❌")
        return
    p = PRICES[level]
    labels = {
        "stars": f"⭐ Stars ({p['stars']})",
        "rub": f"💳 Рубли ({p['rub']}₽)",
        "gram": f"💎 Gram ({p.get('gram', '—')})",
    }
    u = cb.from_user
    admin_text = (
        f"🔔 <b>Новая заявка на оплату</b> 💦\n\n"
        f"👤 {u.full_name}\n"
        f"🆔 <code>{u.id}</code>\n"
        f"🔗 @{u.username if u.username else '—'}\n"
        f"🔓 Уровень: <b>{LEVEL_NAMES[level]}</b>\n"
        f"💰 {labels.get(method, method)}\n\n"
        "Проверь поступление 🥰"
    )
    try:
        await bot.send_message(
            ADMIN_ID, admin_text,
            reply_markup=admin_kb(u.id, level),
            parse_mode="HTML",
        )
    except Exception as e:
        logging.error(f"Ошибка: {e}")

    await cb.answer("Заявка отправлена 🥰")
    await send_clean(
        bot, cb.message.chat.id, u.id,
        "✅ Заявка отправлена!\n\nОжидай подтверждения от админа 💦🥰",
        waiting_kb(),
        also=cb.message.message_id,
    )


@router.callback_query(F.data.startswith("accept_"))
async def accept(cb, bot):
    if cb.from_user.id != ADMIN_ID:
        return await cb.answer("⛔ Нет доступа")
    parts = cb.data.split("_")
    if len(parts) != 3:
        return await cb.answer("Ошибка ❌")
    level = parse_level(parts[1])
    uid = int(parts[2])
    if level is None:
        return await cb.answer("Ошибка ❌")

    if level == "trial":
        if len(trial_photos) < TRIAL_COUNT:
            await cb.answer("Пробник не загружен полностью ❌")
            return
        try:
            await bot.send_message(
                uid,
                "🎉 <b>Оплата подтверждена!</b> 🥰💦\n\n"
                "Твой <b>пробник</b> готов ❤️",
                parse_mode="HTML",
            )
            for fid in trial_photos[:TRIAL_COUNT]:
                await bot.send_photo(uid, fid)
        except Exception as e:
            logging.error(f"Ошибка: {e}")
    else:
        try:
            await bot.send_message(
                uid,
                f"🎉 <b>Оплата подтверждена!</b> 🥰💦\n\n"
                f"Твой доступ к приватке <b>{LEVEL_NAMES[level]}</b> готов ❤️",
                reply_markup=channel_kb(level),
                parse_mode="HTML",
            )
        except Exception as e:
            logging.error(f"Ошибка: {e}")

    await cb.message.edit_text(
        (cb.message.html_text or cb.message.text or "") + f"\n\n✅ <b>Принято</b> ({LEVEL_NAMES[level]}) 💦",
        parse_mode="HTML",
    )
    await cb.answer("Успешно 🥰")


@router.callback_query(F.data.startswith("reject_"))
async def reject(cb, bot):
    if cb.from_user.id != ADMIN_ID:
        return await cb.answer("⛔ Нет доступа")
    uid = int(cb.data.split("_", 1)[1])
    try:
        await bot.send_message(
            uid,
            "❌ <b>Оплата не подтверждена</b> 🥰\n\nПроверь платёж и попробуй снова 💦",
            reply_markup=levels_kb(),
            parse_mode="HTML",
        )
    except Exception as e:
        logging.error(f"Ошибка: {e}")
    await cb.message.edit_text(
        (cb.message.html_text or cb.message.text or "") + "\n\n❌ <b>Отклонено</b>",
        parse_mode="HTML",
    )
    await cb.answer("Отклонено ❌")


@router.callback_query(F.data == "cancel")
async def cancel(cb, bot):
    await cb.answer("Отменено ❌")
    await send_clean(
        bot, cb.message.chat.id, cb.from_user.id,
        "❌ Действие отменено.\n\nВыбери уровень приватки 💦🥰",
        levels_kb(),
        also=cb.message.message_id,
    )


@router.message()
async def fallback(m, bot):
    # Если админ в режиме загрузки, но прислал не фото — подскажем
    if m.from_user.id == ADMIN_ID and trial_upload["step"] is not None:
        await bot.send_message(
            ADMIN_ID,
            f"⚠️ Пришли именно <b>фото</b> ({trial_upload['step']} из {TRIAL_COUNT}) 💦\n"
            "Отмена: /cancel_trial",
            parse_mode="HTML",
        )
        return
    await send_clean(
        bot, m.chat.id, m.from_user.id,
        "Я тебя не понял 🥰\nНапиши /start 💦",
        levels_kb(),
    )


async def main():
    load_trial_photos()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    print("Бот запущен без прокси (через VPN) 💦🥰")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
