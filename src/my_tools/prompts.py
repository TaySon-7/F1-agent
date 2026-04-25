f1_prompt = """
    Инструмент для анализа исторических данных Формулы 1 (1950-2024).

    Работает с локальной базой данных, содержащей:
    - Результаты всех гонок с 1950 по 2024 год
    - Статистику пилотов и команд
    - Информацию о трассах
    - Данные квалификаций

    Доступные действия (параметр action):

    - compare_drivers: Сравнение двух пилотов по статистике.
      Параметры: driver1 (имя первого), driver2 (имя второго), seasons (опционально, например '2023' или '2022,2023')
      Пример: action='compare_drivers', driver1='Max Verstappen', driver2='Lewis Hamilton', seasons='2023'

    - driver_career_stats: Карьерная статистика пилота.
      Параметры: driver_name (имя пилота)
      Пример: action='driver_career_stats', driver_name='Ayrton Senna'

    - best_teams: Лучшие команды по сезонам.
      Параметры: seasons (опционально, например '2023')
      Пример: action='best_teams', seasons='2023'

    - circuit_analysis: Анализ трассы (средняя скорость, количество обгонов, и т.д.).
      Параметры: circuit_name (название трассы)
      Пример: action='circuit_analysis', circuit_name='Monaco'

    - driver_at_circuit: Результаты пилота на конкретной трассе.
      Параметры: driver_name, circuit_name
      Пример: action='driver_at_circuit', driver_name='Max Verstappen', circuit_name='Monza'

    - season_summary: Сводка по сезону.
      Параметры: season (год)
      Пример: action='season_summary', season=2023

    - search_driver: Поиск пилота по имени или фамилии.
      Параметры: query (строка поиска)
      Пример: action='search_driver', query='schumacher'

    - top_drivers: Топ пилотов по разным метрикам.
      Параметры: metric ('wins', 'podiums', 'points', 'fastest_laps'), limit (сколько показать, по умолчанию 10)
      Пример: action='top_drivers', metric='wins', limit=5
    """

f1_inputs = {
    "action": {
        "type": "string",
        "description": "Действие для выполнения",
    },
    "driver1": {
        "type": "string",
        "description": "Имя первого пилота для сравнения",
        "nullable": True,
    },
    "driver2": {
        "type": "string",
        "description": "Имя второго пилота для сравнения",
        "nullable": True,
    },
    "driver_name": {
        "type": "string",
        "description": "Имя пилота для анализа",
        "nullable": True,
    },
    "seasons": {
        "type": "string",
        "description": "Годы через запятую (например, '2022,2023')",
        "nullable": True,
    },
    "season": {
        "type": "integer",
        "description": "Год сезона",
        "nullable": True,
    },
    "circuit_name": {
        "type": "string",
        "description": "Название трассы (например, 'Monaco', 'Monza')",
        "nullable": True,
    },
    "query": {
        "type": "string",
        "description": "Строка для поиска",
        "nullable": True,
    },
    "metric": {
        "type": "string",
        "description": "Метрика для рейтинга: 'wins', 'podiums', 'points', 'fastest_laps'",
        "nullable": True,
    },
    "limit": {
        "type": "integer",
        "description": "Количество результатов (по умолчанию 10)",
        "nullable": True,
    },
}
