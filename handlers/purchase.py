import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler

from config import PRESETS_FILE, SETTINGS_FILE, ORDERS_FILE, ADMIN_ID

def load_presets():
    try:
        with open(PRESETS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def load_settings():
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "payment_details": "Реквизиты не настроены",
            "admin_telegram": "",
            "success_message": "Спасибо за покупку!"
        }

def save_order(order):
    try:
        with open(ORDERS_FILE, 'r', encoding='utf-8') as f:
            orders = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        orders = []

    orders.append(order)

    with open(ORDERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать реквизиты для оплаты"""
    query = update.callback_query
    await query.answer()

    preset_id = query.data.replace("buy_", "")
    presets = load_presets()
    settings = load_settings()

    preset = next((p for p in presets if p['id'] == preset_id), None)

    if not preset:
        await query.message.edit_text("❌ Пресет не найден")
        return

    # Сохраняем выбранный пресет в контексте
    context.user_data['selected_preset'] = preset

    # Формируем текст с реквизитами
    payment_text = settings['payment_details'].replace("{price}", str(preset['price']))

    text = (
        f"📦 *Вы выбрали:* {preset['name']}\n"
        f"💰 *Сумма к оплате:* {preset['price']} ₽\n\n"
        f"{payment_text}\n\n"
        "⚠️ После оплаты нажмите кнопку «Оплатил» ниже"
    )

    keyboard = [
        [InlineKeyboardButton("✅ Оплатил", callback_data=f"paid_{preset['id']}")],
        [InlineKeyboardButton("⬅️ Назад", callback_data=f"preset_{preset['id']}")]
    ]

    # Удаляем фото если было
    if query.message.photo:
        await query.message.delete()
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text=text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    else:
        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )

async def paid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатия 'Оплатил'"""
    query = update.callback_query
    await query.answer()

    preset_id = query.data.replace("paid_", "")
    presets = load_presets()
    settings = load_settings()

    preset = next((p for p in presets if p['id'] == preset_id), None)

    if not preset:
        await query.message.edit_text("❌ Пресет не найден")
        return

    user = query.from_user

    # Сохраняем заказ
    order = {
        "id": f"order_{datetime.now().strftime('%Y%m%d%H%M%S')}_{user.id}",
        "user_id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "preset_id": preset['id'],
        "preset_name": preset['name'],
        "price": preset['price'],
        "status": "pending",
        "created_at": datetime.now().isoformat()
    }
    save_order(order)

    # Формируем сообщение с инструкцией
    success_text = settings['success_message'].replace(
        "{admin_telegram}",
        settings['admin_telegram']
    )

    text = (
        f"🎉 *Отлично!*\n\n"
        f"Вы оформили заказ на пресет *{preset['name']}*\n\n"
        f"{success_text}"
    )

    keyboard = [
        [InlineKeyboardButton("💬 Написать продавцу", url=settings['admin_telegram'])],
        [InlineKeyboardButton("🏠 В главное меню", callback_data="back_to_menu")]
    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )

    # Отправляем уведомление админу
    admin_text = (
        f"🔔 *Новый заказ!*\n\n"
        f"👤 Клиент: {user.first_name}"
        f"{f' (@{user.username})' if user.username else ''}\n"
        f"📦 Пресет: {preset['name']}\n"
        f"💰 Сумма: {preset['price']} ₽\n"
        f"🕐 Время: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n\n"
        f"Ожидайте чек от клиента в личных сообщениях."
    )

    try:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=admin_text,
            parse_mode='Markdown'
        )
    except Exception as e:
        print(f"Ошибка отправки уведомления админу: {e}")

async def back_to_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Вернуться в главное меню"""
    query = update.callback_query
    await query.answer()

    from .start import MAIN_MENU_KEYBOARD

    await query.message.edit_text("🏠 Вы вернулись в главное меню")
    await context.bot.send_message(
        chat_id=query.message.chat_id,
        text="Выберите действие:",
        reply_markup=MAIN_MENU_KEYBOARD
    )

# Экспорт хендлеров
buy_handler = CallbackQueryHandler(buy, pattern=r"^buy_")
paid_handler = CallbackQueryHandler(paid, pattern=r"^paid_")
