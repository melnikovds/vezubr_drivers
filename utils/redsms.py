import requests
import datetime
import time
import re
from pages.login import *

class RedSMSClient:
    def __init__(self):
        acc = accounts["red"]
        self.session = requests.Session()
        self.bearer = acc.get("bearer")

        if not self.bearer:
            raise RuntimeError("Не найден bearer-токен")

    def get_code(self, phone: str, delay: int = 20):
        """
        Ждёт delay секунд, потом запрашивает список сообщений за сегодня
        и ищет SMS с указанным телефоном. Возвращает только код подтверждения.
        """
        time.sleep(delay)  # ждём появления SMS

        today = datetime.datetime.now().strftime("%d.%m.%Y")

        params = {
            "orderBy": "createAt",
            "orderDirection": "desc",
            "page": 1,
            "perPage": 20,
            "createdAtFrom": today,
            "createdAtTo": today,
            "fields": "all"
        }

        headers = {
            "Accept": "application/json, text/plain, */*",
            "User-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
            "Bearer": self.bearer
        }

        resp = self.session.get(f"{SMS_URL}/api/details", headers=headers, params=params)
        if resp.status_code != 200:
            raise RuntimeError(f"Ошибка запроса деталей SMS ({resp.status_code}): {resp.text}")

        data = resp.json()
        items = data.get("items", [])

        phone_with_plus = f"+{phone}"

        for item in items:
            if item.get("to") == phone_with_plus:
                text = item.get("text", "") or ""
                m = re.search(r"\b(\d{4,6})\b", text)
                if m:
                    return m.group(1)
                code = "".join(ch for ch in text if ch.isdigit())
                if code:
                    return code

        raise RuntimeError(f"Не найдено SMS для номера +{phone} за {today}")

# class RedSMSClient:
#     def __init__(self):
#         acc = accounts["red"]
#         self.login = acc["login"]
#         self.password = acc["password"]
#         self.recaptcha_token = acc["_recaptcha_token"]
#         self.session = requests.Session()
#         self.bearer = None
#
#     def auth(self):
#         """
#         Авторизация в RedSMS
#         """
#
#         # проверка наличия авторизации
#         if self.bearer:
#             return self.bearer
#
#         payload = {
#             "login": self.login,
#             "password": self.password,
#             "_recaptcha_token": self.recaptcha_token,
#             "_recaptcha_version": 3,
#             "tfa_ready": True
#         }
#
#         resp = self.session.post(f"{SMS_URL}/api/auth", json=payload)
#         if resp.status_code != 200:
#             raise RuntimeError(f"Ошибка авторизации RedSMS ({resp.status_code}): {resp.text}")
#
#         data = resp.json()
#         self.bearer = data.get("bearer")
#         if not self.bearer:
#             raise RuntimeError(f"Не найдено поле 'bearer' в ответе: {resp.text}")
#         return self.bearer
#
#     def get_code(self, phone: str, delay: int = 20):
#         """
#         Ждёт delay секунд, потом запрашивает список сообщений за сегодня
#         и ищет SMS с указанным телефоном. Возвращает только код подтверждения.
#         """
#         if not self.bearer:
#             raise RuntimeError("Сначала нужно вызвать auth() чтобы получить bearer-токен")
#
#         time.sleep(delay)  # ждём появления SMS
#
#         today = datetime.datetime.now().strftime("%d.%m.%Y")
#
#         params = {
#             "orderBy": "createAt",
#             "orderDirection": "desc",
#             "page": 1,
#             "perPage": 20,
#             "createdAtFrom": today,
#             "createdAtTo": today,
#             "fields": "all"
#         }
#
#         headers = {
#             "Accept": "application/json, text/plain, */*",
#             "Bearer": self.bearer
#         }
#
#         resp = self.session.get(f"{SMS_URL}/api/details", headers=headers, params=params)
#         if resp.status_code != 200:
#             raise RuntimeError(f"Ошибка запроса деталей SMS ({resp.status_code}): {resp.text}")
#
#         data = resp.json()
#         items = data.get("items", [])
#         for item in items:
#             if item.get("to") == f"+{phone}":
#                 text = item.get("text", "")
#
#                 code = "".join([c for c in text if c.isdigit()])
#                 return code
#
#         raise RuntimeError(f"Не найдено SMS для номера +{phone} за {today}")



