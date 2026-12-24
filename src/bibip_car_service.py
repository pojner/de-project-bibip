import json
import os

from models import Car, CarFullInfo, CarStatus, Model, ModelSaleStats, Sale

RECORD_LEN = 500


class CarService:
    def __init__(self, root_directory_path: str) -> None:
        self.root_directory_path = root_directory_path
        self.models_path = os.path.join(root_directory_path, "models.txt")
        self.models_index_path = os.path.join(root_directory_path, "models_index.txt")
        self.cars_path = os.path.join(root_directory_path, "cars.txt")
        self.cars_index_path = os.path.join(root_directory_path, "cars_index.txt")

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

    def _write_index(self, index_path: str, entries: list[tuple[str, int]]) -> None:
        entries.sort(key=lambda pair: pair[0])
        with open(index_path, "w", newline="\n", encoding="utf-8") as f:
            for key, number in entries:
                f.write(f"{key};{number}\n")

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
        raise NotImplementedError

    # Задание 3. Доступные к продаже
    def get_cars(self, status: CarStatus) -> list[Car]:
        raise NotImplementedError

    # Задание 4. Детальная информация
    def get_car_info(self, vin: str) -> CarFullInfo | None:
        raise NotImplementedError

    # Задание 5. Обновление ключевого поля
    def update_vin(self, vin: str, new_vin: str) -> Car:
        raise NotImplementedError

    # Задание 6. Удаление продажи
    def revert_sale(self, sales_number: str) -> Car:
        raise NotImplementedError

    # Задание 7. Самые продаваемые модели
    def top_models_by_sales(self) -> list[ModelSaleStats]:
        raise NotImplementedError
