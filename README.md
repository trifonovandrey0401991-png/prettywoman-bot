# Pretty Woman Presets Bot

Telegram бот для продажи пресетов.

## Локальный запуск

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите бота:
```bash
python bot.py
```

## Деплой на Railway.app

### Шаг 1: Создайте репозиторий на GitHub

1. Создайте новый репозиторий на GitHub
2. Загрузите туда файлы бота:
```bash
cd D:\prettywoman-bot
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/prettywoman-bot.git
git push -u origin main
```

### Шаг 2: Деплой на Railway

1. Зайдите на https://railway.app и войдите через GitHub
2. Нажмите "New Project" → "Deploy from GitHub repo"
3. Выберите репозиторий `prettywoman-bot`
4. Railway автоматически обнаружит Python проект

### Шаг 3: Настройте переменные окружения

В настройках проекта на Railway добавьте:
- `BOT_TOKEN` = ваш токен бота
- `ADMIN_ID` = ваш Telegram ID

### Шаг 4: Проверьте деплой

1. Перейдите в "Deployments" и убедитесь, что статус "Success"
2. Напишите боту в Telegram - он должен ответить!

## Команды бота

### Для всех:
- `/start` - Начать работу с ботом

### Для админа:
- `/admin` - Открыть админ-панель

## Функции админ-панели

1. **Управление пресетами**
   - Добавить новый пресет (название, описание, цена, фото)
   - Редактировать существующий
   - Удалить пресет

2. **Редактировать реквизиты**
   - Изменить текст с реквизитами для оплаты

3. **Статистика**
   - Количество заказов
   - Популярные пресеты

## Интеграция с сайтом

На сайте prettywomankmv.ru кнопка "Пресеты" должна вести на:
```
https://t.me/ВАШ_БОТ?start=presets
```

## Структура файлов

```
prettywoman-bot/
├── bot.py              # Основной файл
├── config.py           # Настройки
├── handlers/           # Обработчики команд
│   ├── start.py        # /start
│   ├── catalog.py      # Каталог
│   ├── purchase.py     # Покупка
│   └── admin.py        # Админка
├── data/               # Данные (JSON)
│   ├── presets.json    # Пресеты
│   ├── settings.json   # Реквизиты
│   └── orders.json     # Заказы
├── requirements.txt
├── Procfile
└── README.md
```
