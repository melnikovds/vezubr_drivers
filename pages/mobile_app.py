from pages.login import *
import requests
import datetime
import random
import re
from typing import Optional
from utils.redsms import RedSMSClient

class MobileApp:
    def __init__(self, client, driver: dict, redsms_client: Optional[RedSMSClient] = None):
        self.client = client
        self.driver = driver
        self.redsms_client = redsms_client
        self.token: Optional[str] = None

    @staticmethod
    def _clean_phone(phone_raw: str) -> str:
        return re.sub(r"\D", "", phone_raw)

    def request_code(self):
        """
        Отправляем запрос на получение SMS-кода
        """
        # очищаем телефон от пробелов и скобок
        cleaned_phone = self._clean_phone(self.driver["applicationPhone"])

        payload = {
            "pushToken": None,
            "tokenType": None,
            "phone": cleaned_phone,
            "isFirstTry": False
        }

        headers = {
            "app-version": "0.9.22",
            "os-version": "16",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

        resp = self.client.post(
            f"{BASE_URL}/v2/mobile/api/auth/phone/request-code",
            json=payload,
            headers=headers
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Не удалось запросить код для {cleaned_phone} ({resp.status_code}): {resp.text}"
            )

        return cleaned_phone  # возвращаем очищенный номер

    def get_sms_code(self, cleaned_phone: Optional[str] = None, delay: int = 20) -> str:
        """
        Получаем код подтверждения из RedSMS
        """
        if cleaned_phone is None:
            cleaned_phone = self._clean_phone(self.driver["applicationPhone"])

        if not self.redsms_client:
            raise RuntimeError("RedSMSClient не передан в MobileApp")

        code = self.redsms_client.get_code(cleaned_phone, delay=delay)
        return code

    def confirm_code(self, cleaned_phone: Optional[str], code: str) -> str:
        """
        Подтверждаем код из SMS и получаем токен для водителя
        """
        if cleaned_phone is None:
            cleaned_phone = self._clean_phone(self.driver["applicationPhone"])

        payload = {
            "phone": cleaned_phone,
            "code": code
        }

        headers = {
            "app-version": "0.9.22",
            "os-version": "16",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

        resp = self.client.post(
            f"{BASE_URL}/v2/mobile/api/auth/phone/confirm-code",
            json=payload,
            headers=headers
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Не удалось подтвердить код для {cleaned_phone} ({resp.status_code}): {resp.text}"
            )

        resp_json = resp.json()
        token = resp_json.get("data", {}).get("token")
        if not token:
            raise RuntimeError(f"Не найден token в ответе: {resp.text}")

        self.token = token
        return token

    def _auth_headers(self, token: Optional[str] = None, app_version: str = "0.9.22", os_version: str = "16"):
        """
        Формируем заголовки с авторизацией
        """
        used_token = token if token is not None else self.token
        if not used_token:
            raise RuntimeError("Token не передан")
        return {
            "app-version": app_version,
            "os-version": os_version,
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {used_token}"
        }

    def switch_driver(self, driver_id: int, token: Optional[str] = None):
        """
        Выбираем водителя
        """
        headers = self._auth_headers(token)
        payload = {"driverId": driver_id}

        print("Payload:", payload)
        print("Headers:", headers)

        resp = self.client.post(
            f"{BASE_URL}/v2/mobile/api/driver/switch",
            json=payload,
            headers=headers
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Не удалось выбрать водителя ({resp.status_code}): {resp.text}"
            )
        return resp.json()

    def switch_vehicle(self, vehicle_id: int, token: Optional[str] = None):
        """
        Выбираем ТС
        """
        headers = self._auth_headers(token)
        payload = {"vehicleId": vehicle_id}

        resp = self.client.post(
            f"{BASE_URL}/v2/mobile/api/vehicle/switch",
            json=payload,
            headers=headers
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Не удалось выбрать ТС ({resp.status_code}): {resp.text}"
            )
        return resp.json()

    def start_truck_delivery(self, truck_delivery_id: str, driver_id: int, token: Optional[str] = None):
        """
        Водитель начинает исполнение назначенного на него рейса
        """
        headers = self._auth_headers(token)
        url = f"{BASE_URL}/v2/mobile/api/truck-deliveries/{truck_delivery_id}/start"
        resp = self.client.post(url, headers=headers)

        if resp.status_code != 200:
            raise RuntimeError(
                f"Водителю {driver_id} не удалось начать исполнение рейса "
                f"({resp.status_code}): {resp.text}"
            )

        return resp.json()

    def send_location(self, token: str, lat: float, lon: float, speed: float = None, battery: int = None):
        """
        Отправка координат
        """
        url = f"{BASE_URL}/v2/mobile/api/vehicle/location/track"

        if speed is None:
            speed = round(random.uniform(20.0, 60.0), 6)

        if battery is None:
            battery = random.randint(40, 100)

        # текущее время
        time_mark = datetime.datetime.now(datetime.UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")

        payload = {
            "points": [
                {
                    "latitude": lat,
                    "longitude": lon,
                    "speed": speed,
                    "timeMark": time_mark
                }
            ],
            "battery": battery
        }

        headers = {
            "app-version": "0.9.22",
            "os-version": "16",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }

        resp = self.client.post(url, json=payload, headers=headers)

        if resp.status_code != 202:
            raise RuntimeError(
                f"Ошибка отправки координат ({resp.status_code}): {resp.text}"
            )

        return resp.json()

    def work_at_point(self, token: str, truck_delivery_id: str, position: int, status: str, lat: float, lon: float):
        """
        Отправка статуса работы на точке
        """
        url = f"{BASE_URL}/v2/mobile/api/truck-deliveries/{truck_delivery_id}/points/update/status"

        status_at = datetime.datetime.now(datetime.UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")

        payload = {
            "position": position,
            "status": status,
            "statusAt": status_at,
            "latitude": lat,
            "longitude": lon
        }

        headers = {
            "app-version": "0.9.22",
            "os-version": "16",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}"
        }

        resp = self.client.post(url, json=payload, headers=headers)

        if resp.status_code != 200:
            raise RuntimeError(
                f"Не удалось обновить статус на точке {position} ({resp.status_code}): {resp.text}"
            )

        return resp.json()







# class MobileApp:
#     def __init__(self, client, redsms_client=None):
#         self.client = client
#         self.redsms_client = redsms_client
#
#     def login_by_phone(self, application_phone: str,
#                        app_version: str = "0.9.22",
#                        os_version: str = "16",
#                        push_token=None,
#                        token_type=None):
#         """
#         Авторизация по номеру телефона
#         """
#         # убираем всё кроме цифр
#         cleaned_phone = re.sub(r"\D", "", application_phone)
#
#         payload = {
#             "pushToken": push_token,
#             "tokenType": token_type,
#             "phone": cleaned_phone,
#             "isFirstTry": False
#         }
#
#         headers = {
#             "app-version": app_version,
#             "os-version": os_version,
#             "Accept": "application/json",
#             "Content-Type": "application/json"
#         }
#
#         resp = self.client.post(
#             f"{BASE_URL}/v2/mobile/api/auth/phone/request-code",
#             json=payload,
#             headers=headers
#         )
#
#         if resp.status_code != 200:
#             raise RuntimeError(
#                 f"Ошибка авторизации по телефону ({resp.status_code}): {resp.text}"
#             )
#
#         return resp.json()
#
#     def get_sms_code(self, application_phone: str, delay: int = 20) -> str:
#         """
#         Получение кода подтверждения для номера телефона водителя
#         """
#         if not self.redsms_client:
#             raise RuntimeError("RedSMSClient не передан в MobileApp")
#
#         # оставляем только цифры
#         cleaned_phone = re.sub(r"\D", "", application_phone)
#
#         # авторизуемся в RedSMS
#         self.redsms_client.auth()
#
#         # получаем код
#         code = self.redsms_client.get_code(cleaned_phone, delay=delay)
#         return code
#
#     def confirm_code(self, application_phone: str, code: str,
#                      app_version: str = "0.9.22",
#                      os_version: str = "16") -> str:
#         """
#         Подтверждение кода из SMS
#         """
#         cleaned_phone = re.sub(r"\D", "", application_phone)
#
#         payload = {
#             "phone": cleaned_phone,
#             "code": code
#         }
#
#         headers = {
#             "app-version": app_version,
#             "os-version": os_version,
#             "Accept": "application/json",
#             "Content-Type": "application/json"
#         }
#
#         resp = self.client.post(
#             f"{BASE_URL}/v2/mobile/api/auth/phone/confirm-code",
#             json=payload,
#             headers=headers
#         )
#
#         if resp.status_code != 200:
#             raise RuntimeError(
#                 f"Ошибка подтверждения кода ({resp.status_code}): {resp.text}"
#             )
#
#         data = resp.json()
#         token = data.get("token")
#         if not token:
#             raise RuntimeError(f"Не найдено поле 'token' в ответе: {resp.text}")
#
#         return token
#
    # def switch_driver(self, ddriver_id: int, token: str,
    #                   app_version: str = "0.9.22",
    #                   os_version: str = "16",):
    #     """
    #     Выбираем водителя
    #     """
    #     headers = {
    #         "app-version": app_version,
    #         "os-version": os_version,
    #         "Accept": "application/json",
    #         "Authorization": token,
    #         "Content-Type": "application/json"
    #     }
    #
    #     payload = {"drivers_id": ddriver_id}
    #
    #     resp = self.client.post(
    #         f"{BASE_URL}/v2/mobile/api/driver/switch",
    #         json=payload,
    #         headers=headers
    #     )
    #
    #     if resp.status_code != 200:
    #         raise RuntimeError(
    #             f"Не удалось выбрать водителя ({resp.status_code}): {resp.text}"
    #         )
    #     return resp.json()
    #
    # def switch_vehicle(self, vehicle_id: int, token: str,
    #                    app_version: str = "0.9.22",
    #                    os_version: str = "16",):
    #     """
    #     Выбираем ТС
    #     """
    #     headers = {
    #         "app-version": app_version,
    #         "os-version": os_version,
    #         "Accept": "application/json",
    #         "Authorization": token,
    #         "Content-Type": "application/json"
    #     }
    #
    #     payload = {"vehicleId": vehicle_id}
    #
    #     resp = self.client.post(
    #         f"{BASE_URL}/v2/mobile/api/vehicle/switch",
    #         json=payload,
    #         headers=headers
    #     )
    #
    #     if resp.status_code != 200:
    #         raise RuntimeError(
    #             f"Не удалось выбрать ТС ({resp.status_code}): {resp.text}"
    #         )
    #     return resp.json()
    #
    # def start_truck_delivery(self, truck_delivery_id: str, driver_id: int, token: str,
    #                          app_version: str = "0.9.22",
    #                          os_version: str = "16"):
    #     """
    #     Водитель начинает исполнение назначенного на него рейса
    #     """
    #     headers = {
    #         "app-version": app_version,
    #         "os-version": os_version,
    #         "Accept": "application/json",
    #         "Authorization": token,
    #         "Content-Type": "application/json"
    #     }
    #
    #     url = f"{BASE_URL}/v2/mobile/api/truck-deliveries/{truck_delivery_id}/start"
    #
    #     resp = self.client.post(url, headers=headers)
    #
    #     if resp.status_code != 200:
    #         raise RuntimeError(
    #             f"Водителю {driver_id} не удалось начать исполнение рейса "
    #             f"({resp.status_code}): {resp.text}"
    #         )
    #
    #     return resp.json()





