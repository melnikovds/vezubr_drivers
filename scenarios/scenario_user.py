import random
import time
from itertools import count
from locust import HttpUser, between, task, SequentialTaskSet
from typing import Optional
from pages.customer_portal import CustomerPortal
from pages.contractor_portal import ContractorPortal
from pages.mobile_app import MobileApp
from utils.redsms import RedSMSClient
from utils.data_loader import load_drivers, load_routes

drivers = load_drivers()
routes = load_routes()
drivers_index = count(0) # счётчик водителей

class ScenarioUser(HttpUser):
    wait_time = between(30, 30)
    tasks = []

    # объявление атрибутов класса
    driver: Optional[dict] = None
    route: Optional[dict] = None
    mobile: Optional[MobileApp] = None
    redsms_client: Optional[RedSMSClient] = None
    token: Optional[str] = None
    truck_delivery_id: Optional[str] = None

    def on_start(self):
        idx = next(drivers_index)
        if idx >= len(drivers):
            self.stop(True) # водители закончились
            return

        self.driver = drivers[idx]
        self.route = random.choice(routes)

        # === заказчик создаёт заявку ===
        self.customer = CustomerPortal(self.client, account_key="lkz")
        self.customer.login()
        request_id = self.customer.create_request(self.route["address_id"])
        print(f"Создана заявка: {request_id}")

        # === подрядчик принимает заявку ===
        self.contractor = ContractorPortal(self.client, account_key="lkp")
        self.contractor.login()
        self.contractor.take_request(request_id)
        truck_delivery_id = self.contractor.create_truck_delivery(request_id, producer_id=2449)
        self.truck_delivery_id = truck_delivery_id
        self.contractor.truck_delivery_appoint(truck_delivery_id,
                                               driver_id=self.driver["driver_id"],
                                               vehicle_id=self.driver["vehicle_id"])

        # === водитель работает в мобильном приложении ===
        self.redsms_client = RedSMSClient()
        self.mobile = MobileApp(self.client, self.driver, redsms_client=self.redsms_client)

        # 1. отправляем запрос на получение кода
        cleaned_phone = self.mobile.request_code()

        # 2. получаем код из RedSMS
        code = self.mobile.get_sms_code(cleaned_phone)

        # 3. подтверждаем код и получаем токен мобильного приложения
        token = self.mobile.confirm_code(cleaned_phone, code)
        self.token = token

        # 4. переключаемся на водителя и ТС
        self.mobile.switch_driver(self.driver["driver_id"], token)
        self.mobile.switch_vehicle(self.driver["vehicle_id"], token)

        # 5. начинаем исполнение рейса
        self.mobile.start_truck_delivery(truck_delivery_id, self.driver["driver_id"], token)
        print(f"Водитель {self.driver['driver_id']} начал исполнение рейса {truck_delivery_id}")

class DriverScenario(SequentialTaskSet):
    user: ScenarioUser

    @task
    def task_first_point(self):
        """Работа на первой точке маршрута"""
        if not self.user.token or not self.user.truck_delivery_id:
            # на случай, если что-то пошло не так в on_start
            self.user.stop(True)
            return

        # берём первую координату
        point = self.user.route["points"][0]
        lat, lon = point["lat"], point["lon"]

        # список статусов работы на точке
        statuses = ["waiting_work", "working", "waiting_documents", "completed"]

        for status in statuses:
            # отправляем координаты
            self.user.mobile.send_location(self.user.token, lat, lon, speed=1.431267)

            # обновляем статус
            self.user.mobile.work_at_point(self.user.token, self.user.truck_delivery_id, position=1,
                                     status=status, lat=lat, lon=lon)

            time.sleep(30)

    @task
    def task_drive_route(self):
        """
        Движение по маршруту: отправка координат каждые 30 секунд.
        Скорость колеблется волнами: от 20 км/ч до 80 км/ч и обратно.
        """
        if not self.user.token or not self.user.truck_delivery_id:
            # на случай, если что-то пошло не так
            return

        points = self.user.route["points"]
        if not points:
            return

        speed = 20
        increasing = True  # направление изменения скорости

        for point in points:
            lat, lon = point["lat"], point["lon"]

            # отправляем координаты
            self.user.mobile.send_location(
                self.user.token, lat, lon,
                speed=float(f"{speed}.{random.randint(100000, 999999)}")
            )

            # обновляем скорость для следующего шага
            if increasing:
                speed += 1
                if speed >= 80:
                    increasing = False
            else:
                speed -= 1
                if speed <= 20:
                    increasing = True

            # задержка между координатами
            time.sleep(30)

    @task
    def task_last_point(self):
        """Работа на последней точке маршрута"""
        if not self.user.token or not self.user.truck_delivery_id:
            return

        point = self.user.route["points"][-1]
        lat, lon = point["lat"], point["lon"]

        statuses = ["waiting_work", "working", "waiting_documents", "completed"]

        for status in statuses:
            # отправляем координаты
            self.user.mobile.send_location(self.user.token, lat, lon, speed=1.432678)

            # обновляем статусы
            self.user.mobile.work_at_point(self.user.token, self.user.truck_delivery_id, position=2,
                                      status=status, lat=lat, lon=lon)

            time.sleep(30)

        print(f"Водитель {self.user.driver['driver_id']} завершил работу на последней точке")
        self.user.stop(True)

ScenarioUser.tasks = [DriverScenario]


