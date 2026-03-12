import telebot
from telebot import types

# ВСТАВЬ СЮДА СВОЙ ТОКЕН
TOKEN = '8593874753:AAEUOzqfBD6h7PabOPH8F8WJZqSglWcfEg4'
bot = telebot.TeleBot(TOKEN)


# 1. КОМАНДА /start - показывает главное меню
@bot.message_handler(commands=['start'])
def start(message):
    # Создаем меню
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("📞 Контакты")
    btn2 = types.KeyboardButton("💰 Цены")
    btn3 = types.KeyboardButton("🖼 Показать фото")
    markup.add(btn1, btn2)
    markup.add(btn3)

    bot.send_message(message.chat.id, f"Привет, {message.from_user.first_name}!", reply_markup=markup)


# 2. ОБРАБОТКА ТЕКСТА И КНОПОК МЕНЮ
@bot.message_handler(content_types=['text'])
def func(message):
    if message.text == "📞 Контакты":
        bot.send_message(message.chat.id, "Наш телефон: +7-999-123-45-67")

    elif message.text == "💰 Цены":
        # Пример с Inline кнопками внутри ответа
        markup = types.InlineKeyboardMarkup()
        btn = types.InlineKeyboardButton("Заказать", callback_data="order")
        markup.add(btn)
        bot.send_message(message.chat.id, "Услуга стоит 500р.", reply_markup=markup)

    elif message.text == "🖼 Показать фото":
        photo_url = "https://avatars.mds.yandex.net/i?id=d03c7a8cf19b32701d5ac8f20e8ec26e_l-4504662-images-thumbs&n=13"
        bot.send_photo(message.chat.id, photo=photo_url, caption="Случайная картинка")

    else:
        bot.send_message(message.chat.id, "Нажмите кнопку в меню внизу 👇")


# 3. ОБРАБОТКА НАЖАТИЙ НА INLINE КНОПКИ
@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == "order":
        bot.answer_callback_query(call.id, "Заявка отправлена!")
        bot.send_message(call.message.chat.id, "Менеджер свяжется с вами.")


# Запуск
print("Бот запущен!")
bot.infinity_polling()