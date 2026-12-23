import telebot
import threading
import os
from http.server import HTTPServer, BaseHTTPRequestHandler

BOT_TOKEN = '9243128991:AAGwEL1vPMX8EL-e21q_kQGYV9As3E7KSl4'
BOT_USERNAME = 'anonuserquestionbot'

bot = telebot.TeleBot(BOT_TOKEN)
active_sessions = {}

# --- HTTP-сервер для health check (Koyeb требует, чтобы приложение слушало порт) ---
def run_health_server():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Bot is alive")
        def log_message(self, *args): pass
    port = int(os.environ.get('PORT', 8000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=run_health_server, daemon=True).start()

# --- Логика бота ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    parts = message.text.split()
    if len(parts) > 1:
        try:
            target_id = int(parts[1])
            active_sessions[user_id] = target_id
            bot.send_message(user_id, "🕵️‍♂️ Теперь всё, что ты напишешь, уйдёт анонимно владельцу ссылки. /stop — выйти.")
            return
        except ValueError:
            pass
    personal_link = f"https://t.me/{BOT_USERNAME}?start={user_id}"
    bot.send_message(
        message.chat.id,
        f"👋 Привет! Я бот для анонимных вопросов.\n\n🔗 Твоя ссылка:\n`{personal_link}`\n\nОтправь её друзьям — они напишут тебе анонимно!",
        parse_mode="Markdown"
    )

@bot.message_handler(commands=['stop'])
def stop_session(message):
    user_id = message.from_user.id
    if user_id in active_sessions:
        del active_sessions[user_id]
        bot.send_message(message.chat.id, "✅ Режим анонимной отправки выключен.")
    else:
        bot.send_message(message.chat.id, "Ты и так не в режиме отправки.")

@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    user_id = message.from_user.id
    if user_id in active_sessions:
        target_id = active_sessions[user_id]
        try:
            bot.send_message(target_id, f"📩 Анонимное сообщение:\n\n💬 {message.text}")
            bot.send_message(user_id, "✅ Отправлено! Пиши ещё или /stop.")
        except Exception:
            bot.send_message(user_id, "❌ Получатель недоступен.")
    else:
        bot.send_message(user_id, "🤔 Напиши /start, чтобы получить ссылку.")

print("Бот запущен! 🚀")
bot.polling(none_stop=True)
