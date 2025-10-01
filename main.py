import telebot
from config import TOKEN, keys
from extensions import APIException, CurrencyConverter

bot = telebot.TeleBot(TOKEN)


@bot.message_handler(commands=['start', 'help'])
def send_instructions(message):
    text = (
        "💱 *Конвертер валют* 💰\n\n"
        "Для конвертации отправьте сообщение в формате:\n"
        "`<валюта1> <валюта2> <количество>`\n\n"
        "*Примеры:*\n"
        "• евро доллар 100\n"
        "• доллар рубль 50\n"
        "• рубль евро 1000\n\n"
        "*Доступные команды:*\n"
        "/start, /help - показать эту инструкцию\n"
        "/values - список доступных валют"
    )
    bot.send_message(message.chat.id, text, parse_mode='Markdown')


@bot.message_handler(commands=['values'])
def send_currencies(message):
    text = "📊 *Доступные валюты:*\n\n"
    for key in keys.keys():
        text += f"• {key}\n"

    bot.send_message(message.chat.id, text, parse_mode='Markdown')


@bot.message_handler(content_types=['text'])
def convert_currency(message):
    try:
        # Разбиваем сообщение на части
        values = message.text.split()

        # Проверяем количество параметров
        if len(values) != 3:
            raise APIException(
                "❌ *Неверный формат запроса!*\n\n"
                "Правильный формат:\n"
                "`<валюта1> <валюта2> <количество>`\n\n"
                "*Пример:* евро рубль 100"
            )

        base, quote, amount = values
        result = CurrencyConverter.get_price(base, quote, amount)

        # Форматируем результат
        result_text = f"{result:.2f}"

        # Отправляем результат
        response_text = (
            f"💫 *Результат конвертации:*\n\n"
            f"💰 {amount} {base} = *{result_text} {quote}*"
        )

        bot.send_message(message.chat.id, response_text, parse_mode='Markdown')

    except APIException as e:
        bot.send_message(message.chat.id, f"❌ {e}", parse_mode='Markdown')
    except Exception as e:
        error_text = (
            f"⚠️ *Произошла непредвиденная ошибка*\n\n"
            f"Попробуйте еще раз или проверьте правильность введенных данных.\n"
            f"Ошибка: {str(e)}"
        )
        bot.send_message(message.chat.id, error_text, parse_mode='Markdown')


if __name__ == "__main__":
    print("Бот запущен...")
    bot.polling(none_stop=True)