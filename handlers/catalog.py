import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, MessageHandler, CallbackQueryHandler, filters

from config import PRESETS_FILE

def load_presets():
    """Загрузить пресеты из файла"""
    try:
        with open(PRESETS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

async def show_catalog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать каталог пресетов"""
    presets = load_presets()

    if not presets:
        text = (
            "😔 К сожалению, каталог пока пуст.\n\n"
            "Пресеты скоро появятся, следите за обновлениями!"
        )
        if update.callback_query:
            await update.callback_query.message.edit_text(text)
        else:
            await update.message.reply_text(text)
        return

    text = "🎨 *Каталог пресетов*\n\nВыберите пресет для просмотра:"

    # Создаём кнопки для каждого пресета
    keyboard = []
    for preset in presets:
        button_text = f"{preset['name']} — {preset['price']} ₽"
        keyboard.append([InlineKeyboardButton(
            button_text,
            callback_data=f"preset_{preset['id']}"
        )])

    reply_markup = InlineKeyboardMarkup(keyboard)

    if update.callback_query:
        await update.callback_query.message.edit_text(
            text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )

async def catalog_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатия кнопки каталога"""
    await show_catalog(update, context)

async def preset_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать детали пресета"""
    query = update.callback_query
    await query.answer()

    preset_id = query.data.replace("preset_", "")
    presets = load_presets()

    preset = next((p for p in presets if p['id'] == preset_id), None)

    if not preset:
        await query.message.edit_text("❌ Пресет не найден")
        return

    text = (
        f"🎨 *{preset['name']}*\n\n"
        f"{preset.get('description', 'Описание отсутствует')}\n\n"
        f"💰 *Цена:* {preset['price']} ₽"
    )

    keyboard = [
        [InlineKeyboardButton(f"💳 Купить за {preset['price']} ₽", callback_data=f"buy_{preset['id']}")],
        [InlineKeyboardButton("⬅️ Назад к каталогу", callback_data="back_to_catalog")]
    ]

    # Если есть фото - отправляем с фото
    if preset.get('photo_url'):
        try:
            await query.message.delete()
            await context.bot.send_photo(
                chat_id=query.message.chat_id,
                photo=preset['photo_url'],
                caption=text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
        except Exception:
            # Если не удалось отправить фото - просто текст
            await query.message.edit_text(
                text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
    else:
        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )

async def back_to_catalog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Вернуться к каталогу"""
    query = update.callback_query
    await query.answer()

    # Если было фото - удаляем и отправляем новое сообщение
    if query.message.photo:
        await query.message.delete()
        # Создаём фейковый update для show_catalog
        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text="Загрузка каталога..."
        )
        # Получаем последнее сообщение и обновляем его
        presets = load_presets()
        if not presets:
            return

        text = "🎨 *Каталог пресетов*\n\nВыберите пресет для просмотра:"
        keyboard = []
        for preset in presets:
            button_text = f"{preset['name']} — {preset['price']} ₽"
            keyboard.append([InlineKeyboardButton(
                button_text,
                callback_data=f"preset_{preset['id']}"
            )])

        await context.bot.send_message(
            chat_id=query.message.chat_id,
            text=text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    else:
        await show_catalog(update, context)

# Экспорт хендлеров
catalog_handler = MessageHandler(filters.Regex(r"^🎨 Каталог пресетов$"), catalog_button)
preset_detail_handler = CallbackQueryHandler(preset_detail, pattern=r"^preset_")
