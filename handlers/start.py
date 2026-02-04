from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, MessageHandler, filters

MAIN_MENU_KEYBOARD = ReplyKeyboardMarkup(
    [["🎨 Каталог пресетов"]],
    resize_keyboard=True
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user

    # Проверяем, пришёл ли пользователь по ссылке с параметром
    if context.args and context.args[0] == "presets":
        # Сразу показываем каталог
        from .catalog import show_catalog
        await show_catalog(update, context)
        return

    welcome_text = (
        f"👋 Привет, {user.first_name}!\n\n"
        "✨ Добро пожаловать в магазин пресетов Pretty Woman!\n\n"
        "Здесь вы можете приобрести профессиональные пресеты "
        "для обработки ваших фотографий.\n\n"
        "Нажмите кнопку ниже, чтобы посмотреть каталог 👇"
    )

    await update.message.reply_text(
        welcome_text,
        reply_markup=MAIN_MENU_KEYBOARD
    )

async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопки возврата в главное меню"""
    await update.message.reply_text(
        "🏠 Главное меню\n\nВыберите действие:",
        reply_markup=MAIN_MENU_KEYBOARD
    )

# Экспорт хендлеров
start_handler = CommandHandler("start", start)
main_menu_handler = MessageHandler(filters.Regex(r"^🏠 В меню$"), main_menu)
