from pages.login import *
from utils.data_loader import DataGenerator

class CustomerPortal:
    def __init__(self, client, account_key="lkz"):
        self.client = client
        self.token = None

        self.headers = {}
        self.account_key = account_key

    def login(self):
        """
        Авторизация Заказчика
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
                f"Ошибка авторизации заказчика ({resp.status_code}): {resp.text}"
            )

        data = resp.json()
        self.token = data.get("token")

        if not self.token:
            raise RuntimeError("Не найден токен в ответе авторизации заказчика")

        # сохраняем хедеры
        self.headers = {
            "Authorization": f"{self.token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*"
        }

    def create_request(self, address_id):
        """
        Создание Заявки Заказчиком
        """
        payload = {
            "deliveryType": "auto",
            "deliverySubType": "ftl",
            "parameters": {
                "orderCategory": 1,
                "bodyTypes": [
                    3,
                    4,
                    7,
                    8
                ],
                "isDangerousGoods": False,
                "vehicleTypeId": 1,
                "isCornerPillarRequired": True,
                "isStrapRequired": False,
                "isChainRequired": True,
                "isNetRequired": False,
                "isTarpaulinRequired": False,
                "isWheelChockRequired": True,
                "isGPSMonitoringRequired": False,
                "isWoodenFloorRequired": True,
                "isDoppelstockRequired": False,
                "isTakeOutPackageRequired": True,
                "orderType": 1,
                "isHydroliftRequired": False,
                "isPalletJackRequired": False,
                "isConicsRequired": True,
                "isThermographRequired": False,
                "isLiftingValidationRequired": False,
                "pointChangeType": 3,
                "isSanitaryPassportRequired": False,
                "isSanitaryBookRequired": False,
                "requiredDocuments": [
                    1010,
                    1020,
                    1030,
                    2010,
                    2020,
                    2030
                ],
                "route": [
                    {
                        "requiredArriveAt": DataGenerator.utc_time_plus(5),
                        "position": 1,
                        "point": address_id[0],
                        "isLoadingWork": True,
                        "isUnloadingWork": False
                    },
                    {
                        "requiredArriveAt": None,
                        "position": 2,
                        "point": address_id[1],
                        "isLoadingWork": False,
                        "isUnloadingWork": True
                    }
                ]
            },
            "shipmentTasks": [],
            "responsibleEmployees": [],
            "comment": None,
            "clientIdentifier": DataGenerator.random_russian_word(),
            "innerComment": None,
            "toStartAtFrom": DataGenerator.utc_time_plus(5),
            "toStartAtTill": DataGenerator.utc_time_plus(10),
            "departurePoint": address_id[0],
            "arrivalPoint": address_id[1],
            "cargoPlaces": [],
            "newCargoPlaces": [],
            "additionalServices": [],
            "parametersForProducers": {
                "shares": [
                    {
                        "producer": 2449,
                        "rate": DataGenerator.random_int()
                    }
                ],
                "selectingStrategy": "rate"
            }
        }

        resp = self.client.post(
            f"{BASE_URL}/v1/api/cargo-delivery-requests/create-and-publish",
            json=payload,
            headers=self.headers
        )

        if resp.status_code != 200:
            raise RuntimeError(
                f"Ошибка создания заявки ({resp.status_code}): {resp.text}"
            )

        data = resp.json()
        request_id = data.get("id")

        if not request_id:
            raise RuntimeError(f"Не найдено поле 'id' в ответе: {resp.text}" )

        return request_id
