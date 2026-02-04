import json
import uuid
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ConversationHandler

from config import ADMIN_ID, PRESETS_FILE, SETTINGS_FILE, ORDERS_FILE

# Состояния для ConversationHandler
(WAITING_PRESET_NAME, WAITING_PRESET_DESC, WAITING_PRESET_PRICE,
 WAITING_PRESET_PHOTO, WAITING_PAYMENT_DETAILS, WAITING_EDIT_NAME,
 WAITING_EDIT_DESC, WAITING_EDIT_PRICE, WAITING_EDIT_PHOTO) = range(9)

def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID

def load_presets():
    try:
        with open(PRESETS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_presets(presets):
    with open(PRESETS_FILE, 'w', encoding='utf-8') as f:
        json.dump(presets, f, ensure_ascii=False, indent=2)

def load_settings():
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"payment_details": "", "admin_telegram": "", "success_message": ""}

def save_settings(settings):
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)

def load_orders():
    try:
        with open(ORDERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Главная админ-панель"""
    user = update.effective_user

    if not is_admin(user.id):
        await update.message.reply_text("⛔ У вас нет доступа к админ-панели")
        return ConversationHandler.END

    keyboard = [
        [InlineKeyboardButton("📦 Управление пресетами", callback_data="admin_presets")],
        [InlineKeyboardButton("💰 Редактировать реквизиты", callback_data="admin_payment")],
        [InlineKeyboardButton("📊 Статистика заказов", callback_data="admin_stats")],
    ]

    await update.message.reply_text(
        "🔐 *Админ-панель*\n\nВыберите действие:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    return ConversationHandler.END

async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопок админ-панели"""
    query = update.callback_query
    await query.answer()

    if not is_admin(query.from_user.id):
        await query.message.edit_text("⛔ У вас нет доступа")
        return ConversationHandler.END

    data = query.data

    if data == "admin_presets":
        return await show_presets_menu(update, context)
    elif data == "admin_payment":
        return await show_payment_settings(update, context)
    elif data == "admin_stats":
        return await show_stats(update, context)
    elif data == "admin_add_preset":
        return await start_add_preset(update, context)
    elif data.startswith("admin_edit_"):
        return await start_edit_preset(update, context)
    elif data.startswith("admin_delete_"):
        return await delete_preset(update, context)
    elif data == "admin_back":
        return await admin_back(update, context)
    elif data == "admin_edit_payment":
        return await start_edit_payment(update, context)

    return ConversationHandler.END

async def show_presets_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню управления пресетами"""
    query = update.callback_query
    presets = load_presets()

    text = "📦 *Управление пресетами*\n\n"

    if presets:
        text += "Текущие пресеты:\n"
        for i, p in enumerate(presets, 1):
            text += f"{i}. {p['name']} — {p['price']} ₽\n"
    else:
        text += "Пресеты пока не добавлены"

    keyboard = [[InlineKeyboardButton("➕ Добавить пресет", callback_data="admin_add_preset")]]

    # Кнопки редактирования/удаления для каждого пресета
    for preset in presets:
        keyboard.append([
            InlineKeyboardButton(f"✏️ {preset['name']}", callback_data=f"admin_edit_{preset['id']}"),
            InlineKeyboardButton("🗑️", callback_data=f"admin_delete_{preset['id']}")
        ])

    keyboard.append([InlineKeyboardButton("⬅️ Назад", callback_data="admin_back")])

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    return ConversationHandler.END

async def start_add_preset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать добавление пресета"""
    query = update.callback_query

    await query.message.edit_text(
        "📝 *Добавление нового пресета*\n\n"
        "Введите название пресета:\n\n"
        "_Отправьте /cancel для отмены_",
        parse_mode='Markdown'
    )
    return WAITING_PRESET_NAME

async def receive_preset_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить название пресета"""
    context.user_data['new_preset'] = {'name': update.message.text}

    await update.message.reply_text(
        "✅ Название сохранено!\n\n"
        "Теперь введите описание пресета:",
        parse_mode='Markdown'
    )
    return WAITING_PRESET_DESC

async def receive_preset_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить описание пресета"""
    context.user_data['new_preset']['description'] = update.message.text

    await update.message.reply_text(
        "✅ Описание сохранено!\n\n"
        "Введите цену пресета (только число в рублях):",
        parse_mode='Markdown'
    )
    return WAITING_PRESET_PRICE

async def receive_preset_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить цену пресета"""
    try:
        price = int(update.message.text.replace(' ', '').replace('₽', '').replace('руб', ''))
        context.user_data['new_preset']['price'] = price
    except ValueError:
        await update.message.reply_text(
            "❌ Введите корректную цену (только число).\n"
            "Например: 500"
        )
        return WAITING_PRESET_PRICE

    keyboard = [[InlineKeyboardButton("⏭️ Пропустить", callback_data="skip_photo")]]

    await update.message.reply_text(
        "✅ Цена сохранена!\n\n"
        "Отправьте фото пресета или нажмите «Пропустить»:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    return WAITING_PRESET_PHOTO

async def receive_preset_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить фото пресета"""
    if update.callback_query:
        # Пропустили фото
        await update.callback_query.answer()
        context.user_data['new_preset']['photo_url'] = None
    else:
        # Получили фото
        photo = update.message.photo[-1]  # Берём самое большое фото
        file = await photo.get_file()
        context.user_data['new_preset']['photo_url'] = file.file_path

    # Сохраняем пресет
    preset = context.user_data['new_preset']
    preset['id'] = f"preset_{uuid.uuid4().hex[:8]}"

    presets = load_presets()
    presets.append(preset)
    save_presets(presets)

    del context.user_data['new_preset']

    text = (
        f"✅ *Пресет успешно добавлен!*\n\n"
        f"📦 Название: {preset['name']}\n"
        f"📝 Описание: {preset['description']}\n"
        f"💰 Цена: {preset['price']} ₽"
    )

    keyboard = [[InlineKeyboardButton("⬅️ К списку пресетов", callback_data="admin_presets")]]

    if update.callback_query:
        await update.callback_query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )

    return ConversationHandler.END

async def start_edit_preset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать редактирование пресета"""
    query = update.callback_query
    preset_id = query.data.replace("admin_edit_", "")

    presets = load_presets()
    preset = next((p for p in presets if p['id'] == preset_id), None)

    if not preset:
        await query.message.edit_text("❌ Пресет не найден")
        return ConversationHandler.END

    context.user_data['editing_preset_id'] = preset_id

    text = (
        f"✏️ *Редактирование пресета*\n\n"
        f"📦 Название: {preset['name']}\n"
        f"📝 Описание: {preset['description']}\n"
        f"💰 Цена: {preset['price']} ₽\n\n"
        "Введите новое название (или /skip чтобы оставить текущее):"
    )

    await query.message.edit_text(text, parse_mode='Markdown')
    return WAITING_EDIT_NAME

async def receive_edit_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить новое название"""
    if update.message.text != '/skip':
        context.user_data['edit_name'] = update.message.text

    await update.message.reply_text(
        "Введите новое описание (или /skip):"
    )
    return WAITING_EDIT_DESC

async def receive_edit_desc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить новое описание"""
    if update.message.text != '/skip':
        context.user_data['edit_desc'] = update.message.text

    await update.message.reply_text(
        "Введите новую цену (или /skip):"
    )
    return WAITING_EDIT_PRICE

async def receive_edit_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получить новую цену и сохранить"""
    presets = load_presets()
    preset_id = context.user_data.get('editing_preset_id')

    for preset in presets:
        if preset['id'] == preset_id:
            if context.user_data.get('edit_name'):
                preset['name'] = context.user_data['edit_name']
            if context.user_data.get('edit_desc'):
                preset['description'] = context.user_data['edit_desc']
            if update.message.text != '/skip':
                try:
                    preset['price'] = int(update.message.text.replace(' ', ''))
                except ValueError:
                    pass
            break

    save_presets(presets)

    # Очищаем данные
    context.user_data.pop('editing_preset_id', None)
    context.user_data.pop('edit_name', None)
    context.user_data.pop('edit_desc', None)

    keyboard = [[InlineKeyboardButton("⬅️ К списку пресетов", callback_data="admin_presets")]]

    await update.message.reply_text(
        "✅ Пресет обновлён!",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return ConversationHandler.END

async def delete_preset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Удалить пресет"""
    query = update.callback_query
    preset_id = query.data.replace("admin_delete_", "")

    presets = load_presets()
    presets = [p for p in presets if p['id'] != preset_id]
    save_presets(presets)

    await query.answer("✅ Пресет удалён")
    return await show_presets_menu(update, context)

async def show_payment_settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать настройки оплаты"""
    query = update.callback_query
    settings = load_settings()

    text = (
        "💰 *Настройки оплаты*\n\n"
        f"*Текущие реквизиты:*\n{settings.get('payment_details', 'Не настроены')}\n\n"
        f"*Телеграм для связи:* {settings.get('admin_telegram', 'Не указан')}"
    )

    keyboard = [
        [InlineKeyboardButton("✏️ Изменить реквизиты", callback_data="admin_edit_payment")],
        [InlineKeyboardButton("⬅️ Назад", callback_data="admin_back")]
    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    return ConversationHandler.END

async def start_edit_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать редактирование реквизитов"""
    query = update.callback_query

    await query.message.edit_text(
        "💳 *Редактирование реквизитов*\n\n"
        "Введите новые реквизиты для оплаты.\n"
        "Используйте `{price}` там, где должна быть цена.\n\n"
        "Пример:\n"
        "```\n"
        "💳 Сбербанк: 1234 5678 9012 3456\n"
        "Получатель: Иванова А.А.\n"
        "Сумма: {price} руб.\n"
        "```\n\n"
        "_Отправьте /cancel для отмены_",
        parse_mode='Markdown'
    )
    return WAITING_PAYMENT_DETAILS

async def receive_payment_details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сохранить новые реквизиты"""
    settings = load_settings()
    settings['payment_details'] = update.message.text
    save_settings(settings)

    keyboard = [[InlineKeyboardButton("⬅️ К настройкам оплаты", callback_data="admin_payment")]]

    await update.message.reply_text(
        "✅ Реквизиты обновлены!",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return ConversationHandler.END

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать статистику"""
    query = update.callback_query
    orders = load_orders()
    presets = load_presets()

    total_orders = len(orders)
    total_sum = sum(o.get('price', 0) for o in orders)

    # Подсчёт по пресетам
    preset_counts = {}
    for order in orders:
        name = order.get('preset_name', 'Неизвестно')
        preset_counts[name] = preset_counts.get(name, 0) + 1

    text = (
        "📊 *Статистика заказов*\n\n"
        f"📦 Всего заказов: {total_orders}\n"
        f"💰 Общая сумма: {total_sum} ₽\n"
        f"🎨 Пресетов в каталоге: {len(presets)}\n\n"
    )

    if preset_counts:
        text += "*Популярные пресеты:*\n"
        for name, count in sorted(preset_counts.items(), key=lambda x: -x[1])[:5]:
            text += f"• {name}: {count} заказов\n"

    keyboard = [[InlineKeyboardButton("⬅️ Назад", callback_data="admin_back")]]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    return ConversationHandler.END

async def admin_back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Вернуться в админ-панель"""
    query = update.callback_query

    keyboard = [
        [InlineKeyboardButton("📦 Управление пресетами", callback_data="admin_presets")],
        [InlineKeyboardButton("💰 Редактировать реквизиты", callback_data="admin_payment")],
        [InlineKeyboardButton("📊 Статистика заказов", callback_data="admin_stats")],
    ]

    await query.message.edit_text(
        "🔐 *Админ-панель*\n\nВыберите действие:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена текущей операции"""
    context.user_data.clear()

    keyboard = [[InlineKeyboardButton("🔐 Админ-панель", callback_data="admin_back")]]

    await update.message.reply_text(
        "❌ Операция отменена",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return ConversationHandler.END

# ConversationHandler для добавления пресета
add_preset_handler = ConversationHandler(
    entry_points=[CallbackQueryHandler(start_add_preset, pattern="^admin_add_preset$")],
    states={
        WAITING_PRESET_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_preset_name)],
        WAITING_PRESET_DESC: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_preset_desc)],
        WAITING_PRESET_PRICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_preset_price)],
        WAITING_PRESET_PHOTO: [
            MessageHandler(filters.PHOTO, receive_preset_photo),
            CallbackQueryHandler(receive_preset_photo, pattern="^skip_photo$")
        ],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
    allow_reentry=True
)

# ConversationHandler для редактирования пресета
edit_preset_handler = ConversationHandler(
    entry_points=[CallbackQueryHandler(start_edit_preset, pattern="^admin_edit_preset_")],
    states={
        WAITING_EDIT_NAME: [MessageHandler(filters.TEXT, receive_edit_name)],
        WAITING_EDIT_DESC: [MessageHandler(filters.TEXT, receive_edit_desc)],
        WAITING_EDIT_PRICE: [MessageHandler(filters.TEXT, receive_edit_price)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
    allow_reentry=True
)

# ConversationHandler для редактирования реквизитов
edit_payment_handler = ConversationHandler(
    entry_points=[CallbackQueryHandler(start_edit_payment, pattern="^admin_edit_payment$")],
    states={
        WAITING_PAYMENT_DETAILS: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_payment_details)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
    allow_reentry=True
)

# Экспорт хендлеров
admin_handler = CommandHandler("admin", admin_panel)
admin_callback_handler = CallbackQueryHandler(admin_callback, pattern="^admin_")
