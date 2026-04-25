# data/fetch_data.py
"""
Скрипт для скачивания исторических данных F1 с Kaggle.
Требуется установить kagglehub: pip install kagglehub
"""

import kagglehub
import pandas as pd
import os
import shutil


def download_f1_data():
    """Скачивает датасет F1 с Kaggle и сохраняет нужные CSV."""

    print("Скачиваем датасет Formula 1 World Championship (1950-2024)...")

    # Скачиваем последнюю версию датасета
    path = kagglehub.dataset_download("rohanrao/formula-1-world-championship-1950-2020")

    print(f"Данные скачаны в: {path}")

    # Список нужных файлов
    required_files = [
        "races.csv",  # Информация о гонках
        "results.csv",  # Результаты гонок
        "drivers.csv",  # Информация о пилотах
        "constructors.csv",  # Информация о командах
        "circuits.csv",  # Информация о трассах
        "qualifying.csv",  # Квалификации
        "driver_standings.csv",  # Положение в чемпионате
    ]

    # Копируем файлы в нашу папку data
    data_dir = os.path.dirname(os.path.abspath(__file__))

    for file in required_files:
        src = os.path.join(path, file)
        dst = os.path.join(data_dir, file)
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"  ✓ {file}")
        else:
            print(f"{file} не найден")

    print(f"\n Данные сохранены в {data_dir}")
    return data_dir

if __name__ == "__main__":
    download_f1_data()