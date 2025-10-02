import random
from datetime import datetime, timedelta, UTC
import json
import os

# папка с данными
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

class DataGenerator:
    @staticmethod
    def random_russian_word(length: int = 8) -> str:
        """
        случайный набор букв на русском,
        length — длина слова
        """
        alphabet = 'абвгдеёжзийклмнопрстуфхцчшщъыьэюя'
        return ''.join(random.choice(alphabet) for _ in range(length))

    @staticmethod
    def utc_time_plus(minutes: int = 5) -> str:
        """
        текущее UTC время + n минут
        """
        dt = datetime.now(UTC) + timedelta(minutes=minutes)
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    @staticmethod
    def random_int(low: int = 100000, high: int = 3200000) -> int:
        """
        случайное целое число
        """
        return random.randint(low, high)

def load_drivers():
    """
    Загружаем список водителей
    """
    file_path = os.path.join(DATA_DIR, "drivers.json")
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_routes():
    """
    Загружаем список маршрутов
    """
    file_path = os.path.join(DATA_DIR, "routes.json")
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)




