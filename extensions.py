import requests
import json
from config import keys, CRYPTOCOMPARE_API_KEY

class APIException(Exception):
    pass

class CurrencyConverter:
    @staticmethod
    def get_price(base: str, quote: str, amount: str) -> float:
        # Приводим к нижнему регистру для удобства
        base_lower = base.lower()
        quote_lower = quote.lower()

        # Проверяем, что валюты разные
        if base_lower == quote_lower:
            raise APIException(f'Невозможно перевести одинаковые валюты: {base}')

        # Проверяем, что валюты есть в словаре
        if base_lower not in keys:
            raise APIException(f'Неизвестная валюта: {base}\nДоступные валюты: {", ".join(keys.keys())}')

        if quote_lower not in keys:
            raise APIException(f'Неизвестная валюта: {quote}\nДоступные валюты: {", ".join(keys.keys())}')

        # Преобразуем количество
        try:
            amount_float = float(amount.replace(',', '.'))
        except ValueError:
            raise APIException(f'Не удалось обработать количество: {amount}')

        # Проверяем, что количество положительное
        if amount_float <= 0:
            raise APIException('Количество валюты должно быть больше 0')

        # Получаем тикеры валют
        base_ticker = keys[base_lower]
        quote_ticker = keys[quote_lower]

        # Используем бесплатное API с ключом
        url = f'https://min-api.cryptocompare.com/data/price?tsyms={quote_ticker}&fsym={base_ticker}'
        headers = {'Authorization': f'Apikey {CRYPTOCOMPARE_API_KEY}'}
        try:
            response = requests.get(url, headers=headers)
            data = json.loads(response.text)

            if 'Response' in data and data['Response'] == 'Error':
                raise APIException('Ошибка API: {data.get("Message", "Неизвестная ошибка")}')

            if quote_ticker not in data:
                raise APIException(f'Не удалось получить курс для валюты {quote}')

            rate = data[quote_ticker]
            return rate * amount_float

        except requests.exceptions.RequestException as e:
            raise APIException(f'Ошибка соединения с API: {str(e)}')