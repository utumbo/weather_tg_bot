import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes
from telegram.ext import filters
import logging
from collections import defaultdict
import os
from dotenv import load_dotenv
load_dotenv()


# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),  # Запись в файл
        logging.StreamHandler()  # Вывод в консоль
    ]
)
logger = logging.getLogger(__name__)

# Токены
TG_TOKEN = "Use you'r token"
OPENWEATER_TOKEN = "Use you'r token"

# Функция для команды /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Привет! я бот погоды\n'
                                  'Просто напиши мне название города (например, Tomsk или Москва).')

# Функция для обработки сообщений с городом

# Счётчик запросов (user_id: количество)
request_count = defaultdict(int)
MAX_REQUESTS = 999  # Лимит

async def handle_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    # Если лимит исчерпан - молча игнорируем запрос
    if request_count[user_id] >= MAX_REQUESTS:
        return
    
    request_count[user_id] += 1  # +1 запрос
    city_name = update.message.text
    url = f'https://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={OPENWEATER_TOKEN}&units=metric'

    try:
        response = requests.get(url)
        response.raise_for_status()  # Проверка на ошибки HTTP
        
        json_weather = response.json()
        data_city = json_weather['name']
        temp_celsius = json_weather['main']['temp']
        weather = json_weather['weather'][0]['main']

        reply_weather = (
            f'🏙️ Город: {data_city}\n'
            f'🌡 Температура: {temp_celsius:.1f}°C\n'
            f'☁️ Погода: {weather}'
        )
        await update.message.reply_text(reply_weather)
        
    except Exception as e:
        await update.message.reply_text("😢 Не могу найти погоду для этого города. Проверь название!")

# Настройка и запуск бота
def main():
    # Создаем приложение
    application = Application.builder().token(TG_TOKEN).build()
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_city))
    
    # Запускаем бота
    print("Бот запущен!")
    application.run_polling()

if __name__ == "__main__":
    main()