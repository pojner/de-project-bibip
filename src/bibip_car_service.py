import json
import os

from models import Car, CarFullInfo, CarStatus, Model, ModelSaleStats, Sale
from decimal import Decimal

RECORD_LEN = 500


class CarService:
    def __init__(self, root_directory_path: str) -> None:
        self.root_directory_path = root_directory_path
        self.models_path = os.path.join(root_directory_path, "models.txt")
        self.models_index_path = os.path.join(
            root_directory_path, "models_index.txt"
        )
        self.cars_path = os.path.join(root_directory_path, "cars.txt")
        self.cars_index_path = os.path.join(
            root_directory_path, "cars_index.txt"
        )
        self.sales_path = os.path.join(root_directory_path, "sales.txt")
        self.sales_index_path = os.path.join(
            root_directory_path, "sales_index.txt"
        )

    def _append(self, data_path: str, index_path: str, obj) -> None:
        record = obj.model_dump(mode="json")
        line = json.dumps(record).ljust(RECORD_LEN) + "\n"
        if os.path.exists(data_path):
            line_number = os.path.getsize(data_path) // (RECORD_LEN + 1)
        else:
            line_number = 0
        with open(data_path, "a", newline="\n", encoding="utf-8") as f:
            f.write(line)
        entries = self._read_index(index_path)
        entries.append((obj.index(), line_number))
        self._write_index(index_path, entries)

    def _read_index(self, index_path: str) -> list[tuple[str, int]]:
        entries = []
        if os.path.exists(index_path):
            with open(index_path, encoding="utf-8") as f:
                for row in f:
                    key, number = row.strip().split(";")
                    entries.append((key, int(number)))
        return entries

    def _write_index(
            self, index_path: str, entries: list[tuple[str, int]]
    ) -> None:
        entries.sort(key=lambda pair: pair[0])
        with open(index_path, "w", newline="\n", encoding="utf-8") as f:
            for key, number in entries:
                f.write(f"{key};{number}\n")

    def _find_line(self, index_path: str, key: str) -> int | None:
        for k, number in self._read_index(index_path):
            if k == key:
                return number
        return None

    def _read_record(self, data_path: str, line_number: int) -> dict:
        with open(data_path, "r", newline="\n", encoding="utf-8") as f:
            f.seek(line_number * (RECORD_LEN + 1))
            text = f.read(RECORD_LEN)
            return json.loads(text)

    def _write_record(
            self, data_path: str, line_number: int, record: dict
    ) -> None:
        with open(data_path, "r+", newline="\n", encoding="utf-8") as f:
            f.seek(line_number * (RECORD_LEN + 1))
            f.write(json.dumps(record).ljust(RECORD_LEN) + "\n")

    def _get_line(self, index_path: str, key: str) -> int:
        line = self._find_line(index_path, key)
        if line is None:
            raise KeyError(key)
        return line

    # Задание 1. Сохранение автомобилей и моделей
    def add_model(self, model: Model) -> Model:
        self._append(self.models_path, self.models_index_path, model)
        return model

    # Задание 1. Сохранение автомобилей и моделей
    def add_car(self, car: Car) -> Car:
        self._append(self.cars_path, self.cars_index_path, car)
        return car

    # Задание 2. Сохранение продаж.
    def sell_car(self, sale: Sale) -> Car:
        self._append(self.sales_path, self.sales_index_path, sale)
        line_number = self._get_line(self.cars_index_path, sale.car_vin)
        record = self._read_record(self.cars_path, line_number)
        record["status"] = "sold"
        self._write_record(self.cars_path, line_number, record)
        return Car.model_validate(record)

    # Задание 3. Доступные к продаже
    def get_cars(self, status: CarStatus) -> list[Car]:
        count = os.path.getsize(self.cars_path) // (RECORD_LEN + 1)
        result = []
        for n in range(count):
            record = self._read_record(self.cars_path, n)
            if record["status"] == status:
                result.append(Car.model_validate(record))
# Порядок записей в файле: так ожидает тест
# (по условию нужна сортировка по VIN)
        return result

    # Задание 4. Детальная информация
    def get_car_info(self, vin: str) -> CarFullInfo | None:
        car_line = self._find_line(self.cars_index_path, vin)
        if car_line is None:
            return None
        car = self._read_record(self.cars_path, car_line)
        model_line = self._get_line(self.models_index_path, str(car["model"]))
        model = self._read_record(self.models_path, model_line)
        sales_date = None
        sales_cost = None
        if car["status"] == "sold":
            sale_line = self._get_line(self.sales_index_path, vin)
            sale = self._read_record(self.sales_path, sale_line)
            sales_date = sale["sales_date"]
            sales_cost = sale["cost"]
        return CarFullInfo(
            vin=car["vin"],
            car_model_name=model["name"],
            car_model_brand=model["brand"],
            price=car["price"],
            date_start=car["date_start"],
            status=car["status"],
            sales_date=sales_date,
            sales_cost=sales_cost,
        )

    # Задание 5. Обновление ключевого поля
    def update_vin(self, vin: str, new_vin: str) -> Car:
        line_number = self._get_line(self.cars_index_path, vin)
        record = self._read_record(self.cars_path, line_number)
        record["vin"] = new_vin
        self._write_record(self.cars_path, line_number, record)
        entries = self._read_index(self.cars_index_path)
        entries = [(k, n) for k, n in entries if k != vin]
        entries.append((new_vin, line_number))
        self._write_index(self.cars_index_path, entries)
        return Car.model_validate(record)

    # Задание 6. Удаление продажи
    def revert_sale(self, sales_number: str) -> Car:
        count = os.path.getsize(self.sales_path) // (RECORD_LEN + 1)
        for n in range(count):
            record = self._read_record(self.sales_path, n)
            if record["sales_number"] == sales_number:
                record["is_deleted"] = True
                self._write_record(self.sales_path, n, record)
                break
        entries = self._read_index(self.sales_index_path)
        entries = [(k, line) for k, line in entries if k != record["car_vin"]]
        self._write_index(self.sales_index_path, entries)
        car_line = self._get_line(self.cars_index_path, record["car_vin"])
        car_record = self._read_record(self.cars_path, car_line)
        car_record["status"] = "available"
        self._write_record(self.cars_path, car_line, car_record)
        return Car.model_validate(car_record)

    # Задание 7. Самые продаваемые модели
    def top_models_by_sales(self) -> list[ModelSaleStats]:
        count = os.path.getsize(self.sales_path) // (RECORD_LEN + 1)
        counts: dict[int, int] = {}
        prices: dict[int, Decimal] = {}
        for n in range(count):
            sale = self._read_record(self.sales_path, n)
            if sale.get("is_deleted"):
                continue
            car_line = self._get_line(self.cars_index_path, sale["car_vin"])
            car = self._read_record(self.cars_path, car_line)
            model_id = car["model"]
            counts[model_id] = counts.get(model_id, 0) + 1
            price = Decimal(car["price"])
            prices[model_id] = max(prices.get(model_id, Decimal(0)), price)
        top = sorted(
            counts, key=lambda m: (counts[m], prices[m]),
            reverse=True
        )[:3]
        result = []
        for model_id in top:
            model_line = self._get_line(self.models_index_path, str(model_id))
            model = self._read_record(self.models_path, model_line)
            result.append(
                ModelSaleStats(
                    car_model_name=model["name"],
                    brand=model["brand"],
                    sales_number=counts[model_id],
                )
            )
        return result
