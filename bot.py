import logging
from telegram import Update
from telegram.ext import Application, CallbackQueryHandler

from config import BOT_TOKEN
from handlers.start import start_handler, main_menu_handler
from handlers.catalog import catalog_handler, preset_detail_handler, back_to_catalog
from handlers.purchase import buy_handler, paid_handler, back_to_menu
from handlers.admin import (
    admin_handler,
    admin_callback_handler,
    add_preset_handler,
    edit_payment_handler
)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Запуск бота"""
    # Создаём приложение
    application = Application.builder().token(BOT_TOKEN).build()

    # Добавляем обработчики в порядке приоритета

    # ConversationHandlers (должны быть первыми)
    application.add_handler(add_preset_handler)
    application.add_handler(edit_payment_handler)

    # Команды
    application.add_handler(start_handler)
    application.add_handler(admin_handler)

    # Кнопки главного меню
    application.add_handler(catalog_handler)
    application.add_handler(main_menu_handler)

    # Callback-обработчики (inline-кнопки)
    application.add_handler(admin_callback_handler)
    application.add_handler(preset_detail_handler)
    application.add_handler(buy_handler)
    application.add_handler(paid_handler)
    application.add_handler(CallbackQueryHandler(back_to_catalog, pattern="^back_to_catalog$"))
    application.add_handler(CallbackQueryHandler(back_to_menu, pattern="^back_to_menu$"))

    # Запускаем бота
    logger.info("Бот запущен!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
