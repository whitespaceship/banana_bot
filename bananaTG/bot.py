import os
import logging
import asyncio
from io import BytesIO
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
import aiohttp
from PIL import Image

# Логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Banana API конфигурация (используем Gemini API key)
BANANA_API_KEY = os.getenv('GEMINI_API_KEY')  # Твой Gemini API key
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')

# Состояния пользователей
user_states = {}
user_images = {}

class UserState:
    def __init__(self):
        self.mode = 'text2img'  # text2img, img2img, img2img_blend
        self.prompt = ''
        self.negative_prompt = 'blurry, bad quality, distorted'
        self.steps = 20
        self.guidance_scale = 7.5
        self.seed = -1
        self.width = 512
        self.height = 512
        self.strength = 0.75
        self.num_images = 1

def get_user_state(user_id):
    if user_id not in user_states:
        user_states[user_id] = UserState()
    return user_states[user_id]

# Keyboard меню
def main_menu_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("🎨 Text → Image", callback_data='mode_text2img'),
            InlineKeyboardButton("🖼️ Image → Image", callback_data='mode_img2img')
        ],
        [
            InlineKeyboardButton("🔀 Blend 2 Images", callback_data='mode_blend'),
            InlineKeyboardButton("⚙️ Settings", callback_data='settings')
        ],
        [
            InlineKeyboardButton("ℹ️ Help", callback_data='help'),
            InlineKeyboardButton("📊 Status", callback_data='status')
        ]
    ]
    return InlineKeyboardMarkup(keyboard)

def settings_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("🎯 Steps", callback_data='set_steps'),
            InlineKeyboardButton("🎚️ Guidance", callback_data='set_guidance')
        ],
        [
            InlineKeyboardButton("📐 Size", callback_data='set_size'),
            InlineKeyboardButton("🎲 Seed", callback_data='set_seed')
        ],
        [
            InlineKeyboardButton("💪 Strength", callback_data='set_strength'),
            InlineKeyboardButton("🔢 Num Images", callback_data='set_num')
        ],
        [InlineKeyboardButton("⬅️ Back", callback_data='main_menu')]
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало работы с ботом"""
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    
    welcome_text = """
🎨 <b>Banana Image Generator Bot</b>

Привет! Я помогу тебе создавать изображения с помощью AI.

<b>Основные режимы:</b>
• Text → Image - генерация из текста
• Image → Image - модификация изображения
• Blend - смешивание двух изображений

<b>Быстрый старт:</b>
1. Выбери режим в меню
2. Отправь промпт или загрузи фото
3. Получи результат

Используй меню ниже для начала работы 👇
"""
    
    await update.message.reply_text(
        welcome_text,
        parse_mode='HTML',
        reply_markup=main_menu_keyboard()
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатий кнопок"""
    query = update.callback_query
    await query.answer()
    
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    
    data = query.data
    
    # Режимы генерации
    if data == 'mode_text2img':
        state.mode = 'text2img'
        text = """
🎨 <b>Text → Image Mode</b>

Просто отправь текстовое описание того, что хочешь сгенерировать.

<b>Пример:</b>
<code>beautiful sunset over mountains, photorealistic, 4k</code>

Текущие настройки:
• Steps: {steps}
• Guidance: {guidance}
• Size: {width}x{height}
""".format(
            steps=state.steps,
            guidance=state.guidance_scale,
            width=state.width,
            height=state.height
        )
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=main_menu_keyboard())
    
    elif data == 'mode_img2img':
        state.mode = 'img2img'
        text = """
🖼️ <b>Image → Image Mode</b>

1. Загрузи изображение
2. Отправь промпт для модификации

Strength: {strength} (0.0-1.0)
Чем выше - тем больше изменений

<b>Пример:</b>
<code>transform into oil painting style</code>
""".format(strength=state.strength)
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=main_menu_keyboard())
    
    elif data == 'mode_blend':
        state.mode = 'img2img_blend'
        text = """
🔀 <b>Blend Two Images Mode</b>

1. Загрузи первое изображение
2. Загрузи второе изображение
3. Отправь промпт (опционально)

Я создам смешанное изображение!
"""
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=main_menu_keyboard())
    
    elif data == 'settings':
        text = """
⚙️ <b>Current Settings</b>

• Mode: {mode}
• Steps: {steps}
• Guidance Scale: {guidance}
• Size: {width}x{height}
• Strength: {strength}
• Seed: {seed}
• Num Images: {num}

Negative Prompt:
<code>{negative}</code>
""".format(
            mode=state.mode,
            steps=state.steps,
            guidance=state.guidance_scale,
            width=state.width,
            height=state.height,
            strength=state.strength,
            seed=state.seed if state.seed > 0 else 'random',
            num=state.num_images,
            negative=state.negative_prompt
        )
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=settings_keyboard())
    
    elif data == 'status':
        text = f"""
📊 <b>Your Status</b>

User ID: <code>{user_id}</code>
Current Mode: {state.mode}
Images Cached: {len(user_images.get(user_id, []))}

Bot Status: ✅ Online
API Status: ✅ Connected
"""
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=main_menu_keyboard())
    
    elif data == 'help':
        text = """
ℹ️ <b>Help & Commands</b>

<b>Commands:</b>
/start - Начать работу
/menu - Показать меню
/status - Статус бота
/settings - Настройки
/clear - Очистить кэш изображений

<b>Text → Image:</b>
Просто отправь текст-описание

<b>Image → Image:</b>
1. Загрузи фото
2. Отправь промпт

<b>Blend:</b>
1. Загрузи 2 фото
2. Опционально промпт

<b>Настройки через команды:</b>
/steps <число> - Шаги (1-50)
/guidance <число> - Guidance (1-20)
/size <ширина>x<высота> - Размер
/strength <число> - Сила (0.0-1.0)
/negative <текст> - Negative prompt
"""
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=main_menu_keyboard())
    
    elif data == 'main_menu':
        await query.edit_message_text(
            "Главное меню - выбери действие:",
            reply_markup=main_menu_keyboard()
        )
    
    # Настройки
    elif data.startswith('set_'):
        setting = data.replace('set_', '')
        text = f"Отправь новое значение для <b>{setting}</b>"
        context.user_data['awaiting_setting'] = setting
        await query.edit_message_text(text, parse_mode='HTML', reply_markup=settings_keyboard())

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка загруженных фотографий"""
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    
    if user_id not in user_images:
        user_images[user_id] = []
    
    # Скачиваем фото
    photo = update.message.photo[-1]
    file = await context.bot.get_file(photo.file_id)
    
    photo_bytes = BytesIO()
    await file.download_to_memory(photo_bytes)
    photo_bytes.seek(0)
    
    user_images[user_id].append(photo_bytes)
    
    if state.mode == 'img2img':
        await update.message.reply_text(
            f"✅ Изображение загружено!\n\nТеперь отправь промпт для модификации.\n\nТекущий strength: {state.strength}"
        )
    elif state.mode == 'img2img_blend':
        count = len(user_images[user_id])
        if count == 1:
            await update.message.reply_text(
                "✅ Первое изображение загружено!\n\nЗагрузи второе изображение для смешивания."
            )
        elif count >= 2:
            await update.message.reply_text(
                "✅ Два изображения загружены!\n\nОтправь промпт или команду /generate для создания."
            )
    else:
        await update.message.reply_text(
            "✅ Изображение сохранено!\n\nДля использования переключись на режим Image→Image"
        )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка текстовых сообщений"""
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    text = update.message.text
    
    # Проверяем, ждем ли мы настройку
    if 'awaiting_setting' in context.user_data:
        setting = context.user_data['awaiting_setting']
        del context.user_data['awaiting_setting']
        
        try:
            if setting == 'steps':
                state.steps = max(1, min(50, int(text)))
                await update.message.reply_text(f"✅ Steps установлены: {state.steps}")
            elif setting == 'guidance':
                state.guidance_scale = max(1.0, min(20.0, float(text)))
                await update.message.reply_text(f"✅ Guidance установлен: {state.guidance_scale}")
            elif setting == 'strength':
                state.strength = max(0.0, min(1.0, float(text)))
                await update.message.reply_text(f"✅ Strength установлен: {state.strength}")
            elif setting == 'seed':
                state.seed = int(text)
                await update.message.reply_text(f"✅ Seed установлен: {state.seed}")
            elif setting == 'num':
                state.num_images = max(1, min(4, int(text)))
                await update.message.reply_text(f"✅ Число изображений: {state.num_images}")
        except ValueError:
            await update.message.reply_text("❌ Неверный формат значения")
        return
    
    # Генерация
    state.prompt = text
    await generate_image(update, context, user_id, state)

async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int, state: UserState):
    """Генерация изображения через Gemini API (Nano Banana)"""
    
    status_msg = await update.message.reply_text("⏳ Генерирую изображение через Gemini...")
    
    try:
        # URL для Gemini API
        gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key={BANANA_API_KEY}"
        
        # Подготовка содержимого
        parts = []
        
        # Добавляем промпт
        prompt_text = f"Generate an image: {state.prompt}"
        if state.negative_prompt:
            prompt_text += f"\nAvoid: {state.negative_prompt}"
        
        parts.append({"text": prompt_text})
        
        # Image to Image режим
        if state.mode in ['img2img', 'img2img_blend']:
            if user_id in user_images and len(user_images[user_id]) > 0:
                # Конвертируем изображение в base64
                import base64
                img_bytes = user_images[user_id][0]
                img_bytes.seek(0)
                img_b64 = base64.b64encode(img_bytes.read()).decode('utf-8')
                
                parts.append({
                    "inline_data": {
                        "mime_type": "image/jpeg",
                        "data": img_b64
                    }
                })
                
                # Blend - добавляем второе изображение
                if state.mode == 'img2img_blend' and len(user_images[user_id]) > 1:
                    img_bytes2 = user_images[user_id][1]
                    img_bytes2.seek(0)
                    img_b64_2 = base64.b64encode(img_bytes2.read()).decode('utf-8')
                    
                    parts.append({
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": img_b64_2
                        }
                    })
        
        # Payload для Gemini API
        payload = {
            "contents": [{
                "parts": parts
            }],
            "generationConfig": {
                "temperature": 0.4,
                "topK": 32,
                "topP": 1,
                "maxOutputTokens": 4096,
                "responseMimeType": "text/plain"
            }
        }
        
        # Вызов Gemini API
        async with aiohttp.ClientSession() as session:
            headers = {"Content-Type": "application/json"}
            
            async with session.post(gemini_url, json=payload, headers=headers) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    
                    await status_msg.delete()
                    
                    # Извлекаем изображения из ответа
                    if "candidates" in result:
                        for candidate in result["candidates"]:
                            if "content" in candidate:
                                for part in candidate["content"].get("parts", []):
                                    # Проверяем наличие inline_data с изображением
                                    if "inline_data" in part:
                                        img_data = part["inline_data"]["data"]
                                        
                                        # Декодируем base64
                                        import base64
                                        img_bytes = base64.b64decode(img_data)
                                        
                                        caption = f"""
🎨 <b>Generated by Gemini (Nano Banana)</b>

Prompt: <code>{state.prompt}</code>
Mode: {state.mode}
"""
                                        
                                        await update.message.reply_photo(
                                            photo=BytesIO(img_bytes),
                                            caption=caption,
                                            parse_mode='HTML'
                                        )
                        
                        # Очищаем кэш изображений
                        if user_id in user_images:
                            user_images[user_id] = []
                    else:
                        await status_msg.edit_text("❌ Ошибка: изображение не сгенерировано")
                else:
                    error_text = await resp.text()
                    await status_msg.edit_text(f"❌ Ошибка API: {resp.status}\n{error_text[:300]}")
    
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        await status_msg.edit_text(f"❌ Ошибка генерации: {str(e)}")

# Команды для быстрой настройки
async def cmd_steps(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    if context.args:
        state.steps = max(1, min(50, int(context.args[0])))
        await update.message.reply_text(f"✅ Steps: {state.steps}")

async def cmd_guidance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    if context.args:
        state.guidance_scale = max(1.0, min(20.0, float(context.args[0])))
        await update.message.reply_text(f"✅ Guidance: {state.guidance_scale}")

async def cmd_strength(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    if context.args:
        state.strength = max(0.0, min(1.0, float(context.args[0])))
        await update.message.reply_text(f"✅ Strength: {state.strength}")

async def cmd_size(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    if context.args:
        try:
            w, h = context.args[0].split('x')
            state.width = int(w)
            state.height = int(h)
            await update.message.reply_text(f"✅ Size: {state.width}x{state.height}")
        except:
            await update.message.reply_text("❌ Формат: /size 512x512")

async def cmd_negative(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    if context.args:
        state.negative_prompt = ' '.join(context.args)
        await update.message.reply_text(f"✅ Negative prompt updated")

async def cmd_clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in user_images:
        user_images[user_id] = []
    await update.message.reply_text("✅ Кэш изображений очищен")

async def cmd_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Главное меню:",
        reply_markup=main_menu_keyboard()
    )

async def cmd_settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    state = get_user_state(user_id)
    
    text = f"""
⚙️ <b>Settings</b>

Steps: {state.steps}
Guidance: {state.guidance_scale}
Size: {state.width}x{state.height}
Strength: {state.strength}
Seed: {state.seed if state.seed > 0 else 'random'}
Num Images: {state.num_images}
"""
    await update.message.reply_text(text, parse_mode='HTML', reply_markup=settings_keyboard())

def main():
    """Запуск бота"""
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("menu", cmd_menu))
    application.add_handler(CommandHandler("settings", cmd_settings))
    application.add_handler(CommandHandler("steps", cmd_steps))
    application.add_handler(CommandHandler("guidance", cmd_guidance))
    application.add_handler(CommandHandler("strength", cmd_strength))
    application.add_handler(CommandHandler("size", cmd_size))
    application.add_handler(CommandHandler("negative", cmd_negative))
    application.add_handler(CommandHandler("clear", cmd_clear))
    
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    logger.info("Bot started!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
