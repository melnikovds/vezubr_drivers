from pages.login import *

class ContractorPortal:
    def __init__(self, client, account_key="lkp"):
        self.client = client
        self.token = None

        self.headers = {}
        self.account_key = account_key

    def login(self):
        """
        Авторизация Подрядчика
        """
        payload = {
            "username": accounts[self.account_key]["email"],
            "password": accounts[self.account_key]["password"]
        }

        resp = self.client.post(
            f"{BASE_URL}/v1/api/user/login",
            json=payload,
            headers={"Content-Type": "application/json",
                     "Accept": "application/json, text/plain, */*"}
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Ошибка авторизации ({resp.status_code}): {resp.text}"
            )

        self.token = resp.json().get("token")

        if not self.token:
            raise RuntimeError("Не найден токен в ответе авторизации подрядчика")

        # сохраняем хедеры
        self.headers = {
            "Authorization": f"{self.token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*"
        }

    def take_request(self, request_id: str):
        """
        Принятие обязательств по Заявке
        """
        url = f"{BASE_URL}/v1/api/cargo-delivery-requests/{request_id}/take"
        resp = self.client.get(url, headers=self.headers)

        if resp.status_code != 200:
            raise RuntimeError(
                f"Ошибка принятия заявки ({resp.status_code}): {resp.text}"
            )
        return resp.json()

    def create_truck_delivery(self, request_id: str, producer_id: int):
        """
        Создание Рейса
        """
        payload = {
            "requests": [request_id],
            "type": "truck",
            "producer": producer_id
        }

        resp = self.client.post(
            f"{BASE_URL}/v1/api/cargo-deliveries/create",
            json=payload,
            headers=self.headers
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Ошибка создания рейса ({resp.status_code}): {resp.text}"
            )

        data = resp.json()
        truck_delivery_id = data.get("id")

        if not truck_delivery_id:
            raise RuntimeError(f"Не найдено поле 'id' в ответе: {resp.text}")

        self.truck_delivery_id = truck_delivery_id
        return truck_delivery_id

    def truck_delivery_appoint(self, truck_delivery_id: str, driver_id: int, vehicle_id: int):
        """
        Назначение водителя и его ТС на Рейс
        """
        payload = {
            "driver": driver_id,
            "vehicle": vehicle_id,
            "isLiftingValidationRequired": True,
            "isAgreeWithAdditionalRequirements": True
        }

        url = f"{BASE_URL}/v1/api/truck-deliveries/{truck_delivery_id}/transport/appoint"
        resp = self.client.post(url, json=payload, headers=self.headers)

        if resp.status_code != 200:
            raise RuntimeError(
                f"Ошибка назначения водителя на рейс ({resp.status_code}): {resp.text}"
            )

        return resp.json()



