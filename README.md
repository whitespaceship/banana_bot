# Telegram Image Generator Bot

Полнофункциональный бот для генерации изображений через Banana API с поддержкой:
- Text → Image генерация
- Image → Image модификация
- Blend двух изображений

## Функционал

### Режимы работы
1. **Text → Image** - генерация из текстового описания
2. **Image → Image** - модификация загруженного изображения
3. **Blend** - смешивание двух изображений

### Настройки
- Steps (шаги генерации): 1-50
- Guidance Scale (точность следования промпту): 1-20
- Size (размер изображения): любой
- Strength (сила модификации): 0.0-1.0
- Seed (для повторяемости)
- Negative Prompt (что исключить)
- Количество изображений: 1-4

### Команды
```
/start - Начать работу с ботом
/menu - Показать главное меню
/settings - Настройки
/steps <число> - Установить шаги (1-50)
/guidance <число> - Установить guidance (1-20)
/size <ширина>x<высота> - Установить размер
/strength <число> - Установить strength (0.0-1.0)
/negative <текст> - Установить negative prompt
/clear - Очистить кэш изображений
```

## Установка и запуск

### Локально

1. Клонируй репозиторий
2. Установи зависимости:
```bash
pip install -r requirements.txt
```

3. Создай `.env` файл:
```bash
cp .env.example .env
```

4. Заполни переменные окружения в `.env`:
```
TELEGRAM_TOKEN=твой_токен_от_BotFather
BANANA_API_KEY=твой_banana_api_key
BANANA_MODEL_KEY=твой_banana_model_key
```

5. Запусти бота:
```bash
python bot.py
```

### Railway Deployment

1. Создай новый проект на Railway.app
2. Подключи этот GitHub репозиторий
3. Добавь переменные окружения в Railway:
   - `TELEGRAM_TOKEN`
   - `BANANA_API_KEY`
   - `BANANA_MODEL_KEY`
4. Railway автоматически задеплоит бота

**Важно**: Railway автоматически определит Python runtime и установит зависимости из `requirements.txt`

## Получение токенов

### Telegram Bot Token
1. Открой [@BotFather](https://t.me/BotFather) в Telegram
2. Отправь `/newbot`
3. Следуй инструкциям
4. Скопируй полученный токен

### Banana API
1. Зарегистрируйся на [banana.dev](https://www.banana.dev/)
2. Создай новый проект
3. Получи API Key и Model Key в настройках проекта

## Использование

1. Отправь `/start` боту в Telegram
2. Выбери режим работы через меню
3. Для Text→Image: просто отправь текст-описание
4. Для Image→Image: 
   - Загрузи фото
   - Отправь промпт для модификации
5. Для Blend:
   - Загрузи первое фото
   - Загрузи второе фото
   - Опционально отправь промпт

## Примеры промптов

**Text → Image:**
```
beautiful sunset over mountains, photorealistic, 4k, detailed
cyberpunk city at night, neon lights, rainy street, cinematic
cute cat wearing a crown, watercolor style, soft colors
```

**Image → Image:**
```
transform into oil painting style
make it look like van gogh painting
add dramatic lighting
convert to pencil sketch
```

**Blend:**
```
merge these images seamlessly
create artistic fusion
blend with surreal style
```

## Структура проекта

```
telegram-image-bot/
├── bot.py              # Основной код бота
├── requirements.txt    # Python зависимости
├── Procfile           # Команда запуска для Railway
├── railway.json       # Конфигурация Railway
├── runtime.txt        # Версия Python
├── .env.example       # Пример переменных окружения
└── README.md          # Документация
```

## Технологии

- **python-telegram-bot** - взаимодействие с Telegram API
- **aiohttp** - асинхронные HTTP запросы к Banana API
- **Pillow** - обработка изображений
- **Banana API** - генерация изображений через AI

## Troubleshooting

### Бот не отвечает
- Проверь правильность `TELEGRAM_TOKEN`
- Убедись что бот запущен
- Проверь логи Railway

### Ошибки генерации
- Проверь `BANANA_API_KEY` и `BANANA_MODEL_KEY`
- Убедись что у тебя есть кредиты на Banana
- Проверь формат промпта

### Railway deployment issues
- Убедись что все environment variables установлены
- Проверь логи в Railway dashboard
- Проверь что `requirements.txt` содержит все зависимости

## License

MIT

## Support

Если есть вопросы или проблемы, открой issue на GitHub или напиши в Telegram.
