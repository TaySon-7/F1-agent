import requests
from typing import Optional, Dict, List
from smolagents import Tool
from datetime import datetime


class OpenF1Tool(Tool):
    name = "openf1_api"
    description = """
    Инструмент для получения данных Формулы 1 через OpenF1 API (openf1.org).

    OpenF1 предоставляет реальные данные F1 начиная с сезона 2023, включая:
    - Результаты гонок и квалификаций
    - Положение в чемпионате пилотов и конструкторов
    - Расписание сессий
    - Поиск пилотов и команд

    Доступные действия (параметр action):

    - get_race_results: Результаты гонки по сезону и локации.
      Параметры: season (год), round (название трассы или страна, например 'monaco', 'italy', 'great_britain')
      Пример: action='get_race_results', season=2023, round='monaco'

    - get_driver_results: Результаты конкретного пилота за сезон.
      Параметры: season (год), driver_name (имя и фамилия, например 'Max Verstappen')
      Пример: action='get_driver_results', season=2023, driver_name='Max Verstappen'

    - get_season_schedule: Расписание всех гонок сезона.
      Параметры: season (год)
      Пример: action='get_season_schedule', season=2024

    - get_driver_standings: Положение пилотов в чемпионате после сезона.
      Параметры: season (год)
      Пример: action='get_driver_standings', season=2023

    - get_constructor_standings: Положение конструкторов в чемпионате.
      Параметры: season (год)
      Пример: action='get_constructor_standings', season=2023

    - search_drivers: Поиск пилота по имени.
      Параметры: query (имя или часть имени, например 'ver' найдет Verstappen)
      Пример: action='search_drivers', query='verstappen'
    """
    inputs = {
        "action": {
            "type": "string",
            "description": "Действие для выполнения",
        },
        "season": {
            "type": "integer",
            "description": "Год сезона (2023 или позже)",
            "nullable": True,
        },
        "round": {
            "type": "string",
            "description": "Локация гонки: 'monaco', 'italy', 'great_britain', 'spain', и т.д.",
            "nullable": True,
        },
        "driver_name": {
            "type": "string",
            "description": "Полное имя пилота (например, 'Max Verstappen')",
            "nullable": True,
        },
        "query": {
            "type": "string",
            "description": "Строка для поиска пилота",
            "nullable": True,
        },
    }
    output_type = "string"

    BASE_URL = "https://api.openf1.org/v1"

    LOCATION_MAP = {
        "bahrain": "Bahrain Grand Prix",
        "saudi_arabia": "Saudi Arabian Grand Prix",
        "australia": "Australian Grand Prix",
        "japan": "Japanese Grand Prix",
        "china": "Chinese Grand Prix",
        "miami": "Miami Grand Prix",
        "emilia_romagna": "Emilia Romagna Grand Prix",
        "monaco": "Monaco Grand Prix",
        "spain": "Spanish Grand Prix",
        "canada": "Canadian Grand Prix",
        "austria": "Austrian Grand Prix",
        "great_britain": "British Grand Prix",
        "hungary": "Hungarian Grand Prix",
        "belgium": "Belgian Grand Prix",
        "netherlands": "Dutch Grand Prix",
        "italy": "Italian Grand Prix",
        "azerbaijan": "Azerbaijan Grand Prix",
        "singapore": "Singapore Grand Prix",
        "united_states": "United States Grand Prix",
        "mexico": "Mexico City Grand Prix",
        "brazil": "São Paulo Grand Prix",
        "las_vegas": "Las Vegas Grand Prix",
        "qatar": "Qatar Grand Prix",
        "abu_dhabi": "Abu Dhabi Grand Prix",
    }

    def __init__(self):
        super().__init__()
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "F1StrategyAnalyst/1.0"
        })

    def forward(
            self,
            action: str,
            season: Optional[int] = None,
            round: Optional[str] = None,
            driver_name: Optional[str] = None,
            query: Optional[str] = None,
    ) -> str:
        """Выполняет запрос к OpenF1 API и возвращает отформатированный результат."""

        try:
            if action == "get_race_results":
                return self._get_race_results(season, round)
            elif action == "get_driver_results":
                return self._get_driver_results(season, driver_name)
            elif action == "get_season_schedule":
                return self._get_season_schedule(season)
            elif action == "get_driver_standings":
                return self._get_driver_standings(season)
            elif action == "get_constructor_standings":
                return self._get_constructor_standings(season)
            elif action == "search_drivers":
                return self._search_drivers(query)
            else:
                return f"Неизвестное действие '{action}'"
        except Exception as e:
            return f"Ошибка при запросе к OpenF1 API: {str(e)}"

    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> List[Dict]:
        """Выполняет GET-запрос к OpenF1 API."""
        url = f"{self.BASE_URL}/{endpoint}"
        response = self.session.get(url, params=params, timeout=15)
        response.raise_for_status()
        return response.json()

    def _format_race_results(self, sessions: List[Dict], season: int, location: str) -> str:
        """Форматирует результаты гонки."""
        if not sessions:
            return f"Гонка в {location} за {season} год не найдена"

        race_session = None
        for session in sessions:
            if session.get("session_type") == "Race":
                race_session = session
                break

        if not race_session:
            return f"Результаты гонки для {location} {season} не найдены"

        session_key = race_session.get("session_key")

        position_data = self._make_request(
            "position",
            {"session_key": session_key}
        )

        drivers_data = self._make_request(
            "drivers",
            {"session_key": session_key}
        )

        drivers_dict = {}
        for driver in drivers_data:
            drivers_dict[driver.get("driver_number")] = driver.get("full_name", "Unknown")


        final_positions = {}
        for pos in position_data:
            driver_num = pos.get("driver_number")
            position = pos.get("position")
            if driver_num not in final_positions or pos.get("date") > final_positions[driver_num].get("date", ""):
                final_positions[driver_num] = pos


        location_name = self.LOCATION_MAP.get(location, location.upper())
        lines = [f"{location_name} {season}", ""]
        lines.append(f"{'Поз':<4} {'Гонщик':<30} {'Позиция':<8}")
        lines.append("-" * 45)


        sorted_results = sorted(final_positions.items(), key=lambda x: x[1].get("position", 99))

        for driver_num, pos_data in sorted_results:
            position = pos_data.get("position", "?")
            driver = drivers_dict.get(driver_num, f"Driver #{driver_num}")
            lines.append(f"{position:<4} {driver:<30} {position:<8}")

        return "\n".join(lines)

    def _get_race_results(self, season: int, round: str) -> str:
        """Получает результаты конкретной гонки."""
        if not season or not round:
            return "Укажите season и round"

        if season < 2023:
            return f"OpenF1 содержит данные только с 2023 года. Запрошен {season}."

        location_key = round.lower().replace(" ", "_")

        sessions = self._make_request(
            "sessions",
            {
                "country_name": location_key.replace("_", " ").title(),
                "year": season
            }
        )

        return self._format_race_results(sessions, season, location_key)

    def _get_driver_results(self, season: int, driver_name: str) -> str:
        """Получает результаты конкретного пилота за сезон."""
        if not season or not driver_name:
            return "Укажите season и driver_name"

        if season < 2023:
            return f"Данные доступны только с 2023 года"

        sessions = self._make_request(
            "sessions",
            {"year": season}
        )

        race_sessions = [s for s in sessions if s.get("session_type") == "Race"]

        if not race_sessions:
            return f"Гонки сезона {season} не найдены"

        lines = [f"Результаты {driver_name} в сезоне {season}", ""]
        total_points = 0
        race_count = 0

        for session in race_sessions:
            session_key = session.get("session_key")
            country = session.get("country_name", "Unknown")

            positions = self._make_request(
                "position",
                {"session_key": session_key}
            )

            driver_number = None
            for pos in positions:
                if not driver_number:
                    drivers = self._make_request(
                        "drivers",
                        {"session_key": session_key}
                    )
                    for d in drivers:
                        if driver_name.lower() in d.get("full_name", "").lower():
                            driver_number = d.get("driver_number")
                            break

            if driver_number:
                driver_positions = [p for p in positions if p.get("driver_number") == driver_number]
                if driver_positions:
                    final_pos = driver_positions[-1].get("position", "?")
                    points = self._calculate_points(final_pos)
                    total_points += points
                    race_count += 1

                    lines.append(f"{country:<20} Поз: {final_pos:<3} Очки: {points}")

        lines.extend(["", f"Всего очков: {total_points}", f"Гонок: {race_count}"])
        return "\n".join(lines)

    def _get_season_schedule(self, season: int) -> str:
        """Получает расписание гонок сезона."""
        if not season:
            return " Укажите season"

        if season < 2023:
            return f" Данные доступны только с 2023 года"

        sessions = self._make_request(
            "sessions",
            {"year": season, "session_type": "Race"}
        )

        if not sessions:
            return f"Расписание сезона {season} не найдено"

        lines = [f"📅 Календарь F1 {season}", ""]
        lines.append(f"{'Этап':<6} {'Гран-при':<35} {'Дата':<12}")
        lines.append("-" * 55)

        for i, session in enumerate(sessions, 1):
            country = session.get("country_name", "Unknown")
            date = session.get("date_start", "Unknown")[:10]
            grand_prix = self.LOCATION_MAP.get(country.lower().replace(" ", "_"), f"{country} Grand Prix")
            lines.append(f"{i:<6} {grand_prix:<35} {date:<12}")

        return "\n".join(lines)

    def _get_driver_standings(self, season: int) -> str:
        """Получает положение в чемпионате пилотов."""
        if not season:
            return "Укажите season"

        if season < 2023:
            return f"Данные доступны только с 2023 года"


        sessions = self._make_request(
            "sessions",
            {"year": season, "session_type": "Race"}
        )

        if not sessions:
            return f"Сезон {season} не найден"

        driver_stats = {}

        for session in sessions:
            session_key = session.get("session_key")

            positions = self._make_request(
                "position",
                {"session_key": session_key}
            )


            drivers = self._make_request(
                "drivers",
                {"session_key": session_key}
            )

            driver_map = {d["driver_number"]: d["full_name"] for d in drivers}


            last_positions = {}
            for pos in positions:
                driver_num = pos.get("driver_number")
                if driver_num not in last_positions or pos.get("date", "") > last_positions[driver_num].get("date", ""):
                    last_positions[driver_num] = pos

            for driver_num, pos_data in last_positions.items():
                position = pos_data.get("position", 20)
                points = self._calculate_points(position)

                if driver_num not in driver_stats:
                    driver_stats[driver_num] = {
                        "name": driver_map.get(driver_num, f"Driver #{driver_num}"),
                        "points": 0,
                        "wins": 0
                    }

                driver_stats[driver_num]["points"] += points
                if position == 1:
                    driver_stats[driver_num]["wins"] += 1

        sorted_standings = sorted(driver_stats.items(), key=lambda x: x[1]["points"], reverse=True)

        lines = [f"Чемпионат пилотов {season}", ""]
        lines.append(f"{'Поз':<4} {'Гонщик':<30} {'Очки':<6} {'Побед':<6}")
        lines.append("-" * 50)

        for i, (_, stats) in enumerate(sorted_standings, 1):
            lines.append(f"{i:<4} {stats['name']:<30} {stats['points']:<6} {stats['wins']:<6}")

        return "\n".join(lines)

    def _get_constructor_standings(self, season: int) -> str:
        """Получает Кубок конструкторов."""
        if not season:
            return "Укажите season"

        if season < 2023:
            return f"Данные доступны только с 2023 года"

        return "OpenF1 не предоставляет прямых данных о Кубке конструкторов. Рекомендую использовать get_driver_standings для просмотра результатов пилотов."

    def _search_drivers(self, query: str) -> str:
        """Ищет пилота по имени."""
        if not query:
            return "Укажите query для поиска"

        current_year = datetime.now().year
        sessions = self._make_request(
            "sessions",
            {"year": current_year}
        )

        if not sessions:
            sessions = self._make_request(
                "sessions",
                {"year": 2023}
            )

        if not sessions:
            return "Не удалось получить список пилотов"

        session_key = sessions[0].get("session_key")
        drivers = self._make_request(
            "drivers",
            {"session_key": session_key}
        )

        query_lower = query.lower()
        matching_drivers = [
            d for d in drivers
            if query_lower in d.get("full_name", "").lower() or
               query_lower in d.get("name_acronym", "").lower()
        ]

        if not matching_drivers:
            return f"Пилот '{query}' не найден"

        lines = [f"Найдено пилотов: {len(matching_drivers)}", ""]
        for driver in matching_drivers:
            full_name = driver.get("full_name", "Unknown")
            team = driver.get("team_name", "Unknown")
            number = driver.get("driver_number", "?")
            country = driver.get("country_code", "?")
            lines.append(f"• {full_name} (#{number}) - {team} ({country})")

        return "\n".join(lines)

    def _calculate_points(self, position) -> int:
        """Рассчитывает очки за позицию (топ-10)."""
        if not isinstance(position, (int, float)) or position > 20:
            return 0

        position = int(position)
        points_map = {
            1: 25, 2: 18, 3: 15, 4: 12, 5: 10,
            6: 8, 7: 6, 8: 4, 9: 2, 10: 1
        }
        return points_map.get(position, 0)


if __name__ == "__main__":
    tool = OpenF1Tool()