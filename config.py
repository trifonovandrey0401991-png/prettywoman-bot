import os

# Токен бота от @BotFather
BOT_TOKEN = os.getenv("BOT_TOKEN", "8518373519:AAHIFKVNMxqcu5qduOGcet8TyK2NTaPHJQg")

# Telegram ID админа (для доступа к /admin)
ADMIN_ID = int(os.getenv("ADMIN_ID", "600938652"))

# Личный телеграм для связи
ADMIN_TELEGRAM = "https://t.me/gorovushka"

# Пути к файлам данных
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PRESETS_FILE = os.path.join(DATA_DIR, "presets.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.json")
