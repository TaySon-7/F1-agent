from pathlib import Path

import pandas as pd
import os
from typing import Optional, Dict
from smolagents import Tool

from my_tools.prompts import f1_prompt, f1_inputs


class F1DataAnalysisTool(Tool):
    name = "f1_data_analysis"
    description = f1_prompt
    inputs = f1_inputs
    output_type = "string"

    def __init__(self, data_dir: str = "data"):
        super().__init__()
        self.data_dir = data_dir
        self._load_data()

    def _load_data(self):
        """Загружает все CSV файлы в pandas DataFrame."""
        try:
            self.races = pd.read_csv(os.path.join(self.data_dir, "races.csv"))
            self.results = pd.read_csv(os.path.join(self.data_dir, "results.csv"))
            self.drivers = pd.read_csv(os.path.join(self.data_dir, "drivers.csv"))
            self.constructors = pd.read_csv(os.path.join(self.data_dir, "constructors.csv"))
            self.circuits = pd.read_csv(os.path.join(self.data_dir, "circuits.csv"))
            self.qualifying = pd.read_csv(os.path.join(self.data_dir, "qualifying.csv"))
            self.driver_standings = pd.read_csv(os.path.join(self.data_dir, "driver_standings.csv"))

            self.results_full = self.results.merge(
                self.drivers[['driverId', 'forename', 'surname']],
                on='driverId'
            )
            self.results_full['full_name'] = self.results_full['forename'] + ' ' + self.results_full['surname']

            self.results_full = self.results_full.merge(
                self.races[['raceId', 'year', 'name', 'circuitId']],
                on='raceId'
            )
            self.results_full = self.results_full.merge(
                self.circuits[['circuitId', 'name', 'country', 'location']],
                on='circuitId'
            )

            print("Данные F1 успешно загружены")
            print(f"Гонок: {len(self.races)}")
            print(f"Пилотов: {len(self.drivers)}")
            print(f"Результатов: {len(self.results)}")

        except Exception as e:
            print(f"Ошибка загрузки данных: {e}")
            print("Запустите data/fetch_data.py для скачивания датасета")

    def forward(
            self,
            action: str,
            driver1: Optional[str] = None,
            driver2: Optional[str] = None,
            driver_name: Optional[str] = None,
            seasons: Optional[str] = None,
            season: Optional[int] = None,
            circuit_name: Optional[str] = None,
            query: Optional[str] = None,
            metric: Optional[str] = None,
            limit: Optional[int] = 10,
    ) -> str:
        """Выполняет анализ данных."""

        try:
            if action == "compare_drivers":
                return self._compare_drivers(driver1, driver2, seasons)
            elif action == "driver_career_stats":
                return self._driver_career_stats(driver_name)
            elif action == "best_teams":
                return self._best_teams(seasons)
            elif action == "circuit_analysis":
                return self._circuit_analysis(circuit_name)
            elif action == "driver_at_circuit":
                return self._driver_at_circuit(driver_name, circuit_name)
            elif action == "season_summary":
                return self._season_summary(season)
            elif action == "search_driver":
                return self._search_driver(query)
            elif action == "top_drivers":
                return self._top_drivers(metric, limit)
            else:
                return f"Неизвестное действие '{action}'"
        except Exception as e:
            return f"Ошибка анализа: {str(e)}"

    def _compare_drivers(self, driver1: str, driver2: str, seasons: Optional[str]) -> str:
        """Сравнивает двух пилотов."""
        if not driver1 or not driver2:
            return "Укажите имена обоих пилотов (driver1 и driver2)"

        data = self.results_full
        if seasons:
            years = [int(y.strip()) for y in seasons.split(",")]
            data = data[data['year'].isin(years)]


        driver1_data = data[data['full_name'].str.contains(driver1, case=False, na=False)]
        driver2_data = data[data['full_name'].str.contains(driver2, case=False, na=False)]

        if driver1_data.empty:
            return f"Пилот '{driver1}' не найден"
        if driver2_data.empty:
            return f"Пилот '{driver2}' не найден"


        stats1 = self._calculate_driver_stats(driver1_data)
        stats2 = self._calculate_driver_stats(driver2_data)

        driver1_name = driver1_data['full_name'].iloc[0]
        driver2_name = driver2_data['full_name'].iloc[0]

        lines = [f"Сравнение пилотов", ""]
        lines.append(f"{'Метрика':<25} {driver1_name:<25} {driver2_name:<25}")
        lines.append("-" * 75)

        metrics = [
            ("Гонок", "races"),
            ("Побед", "wins"),
            ("Подиумов", "podiums"),
            ("Поул-позиций", "poles"),
            ("Очков", "points"),
            ("Лучших кругов", "fastest_laps"),
            ("Средняя позиция", "avg_position"),
            ("Финишей в очках", "points_finishes"),
        ]

        for metric_name, key in metrics:
            val1 = stats1.get(key, 0)
            val2 = stats2.get(key, 0)

            if isinstance(val1, float):
                val1_str = f"{val1:.2f}"
                val2_str = f"{val2:.2f}"
            else:
                val1_str = str(val1)
                val2_str = str(val2)


            if key == "avg_position":
                better = "<<" if val1 < val2 else (">>" if val1 > val2 else "==")
            else:
                better = "<<" if val1 > val2 else (">>" if val1 < val2 else "==")

            lines.append(f"{metric_name:<25} {val1_str + ' ' + better:<25} {val2_str:<25}")

        return "\n".join(lines)

    def _driver_career_stats(self, driver_name: str) -> str:
        """Показывает карьерную статистику пилота."""
        if not driver_name:
            return "Укажите имя пилота"

        driver_data = self.results_full[
            self.results_full['full_name'].str.contains(driver_name, case=False, na=False)
        ]

        if driver_data.empty:
            return f"Пилот '{driver_name}' не найден"

        name = driver_data['full_name'].iloc[0]
        stats = self._calculate_driver_stats(driver_data)


        driver_info = self.drivers[
            self.drivers['forename'].str.contains(driver_name, case=False, na=False) |
            self.drivers['surname'].str.contains(driver_name, case=False, na=False)
            ].iloc[0]

        first_race = driver_data['year'].min()
        last_race = driver_data['year'].max()
        teams = driver_data['name_x'].unique()

        lines = [f"Карьера {name}", ""]
        lines.append(f"Национальность: {driver_info.get('nationality', 'Неизвестно')}")
        lines.append(f"Дата рождения: {driver_info.get('dob', 'Неизвестно')}")
        lines.append(f"Сезоны: {first_race}–{last_race}")
        lines.append(f"Команды: {', '.join(teams[:5])}")
        lines.append("")
        lines.append(f"{'Метрика':<30} {'Значение':<15}")
        lines.append("-" * 45)

        career_metrics = [
            ("Гонок", stats.get("races", 0)),
            ("Побед", stats.get("wins", 0)),
            ("Подиумов", stats.get("podiums", 0)),
            ("Поул-позиций", stats.get("poles", 0)),
            ("Всего очков", stats.get("points", 0)),
            ("Лучших кругов", stats.get("fastest_laps", 0)),
            ("Средняя позиция на финише", f"{stats.get('avg_position', 0):.2f}"),
            ("Процент побед", f"{stats.get('win_rate', 0):.1f}%"),
            ("Процент подиумов", f"{stats.get('podium_rate', 0):.1f}%"),
        ]

        for metric_name, value in career_metrics:
            lines.append(f"{metric_name:<30} {value:<15}")

        return "\n".join(lines)

    def _best_teams(self, seasons: Optional[str]) -> str:
        """Показывает лучшие команды."""
        data = self.results_full
        if seasons:
            years = [int(y.strip()) for y in seasons.split(",")]
            data = data[data['year'].isin(years)]

        team_stats = data.groupby('name_x').agg({
            'points': 'sum',
            'positionOrder': lambda x: (x == 1).sum(),
            'raceId': 'count'
        }).reset_index()

        team_stats.columns = ['Команда', 'Всего очков', 'Побед', 'Гонок']
        team_stats = team_stats.sort_values('Всего очков', ascending=False).head(10)

        lines = [f"Лучшие команды", ""]
        lines.append(f"{'Поз':<4} {'Команда':<25} {'Очки':<8} {'Побед':<6} {'Гонок':<6}")
        lines.append("-" * 55)

        for i, (_, team) in enumerate(team_stats.iterrows(), 1):
            lines.append(
                f"{i:<4} {team['Команда']:<25} "
                f"{int(team['Всего очков']):<8} "
                f"{int(team['Побед']):<6} "
                f"{int(team['Гонок']):<6}"
            )

        return "\n".join(lines)

    def _circuit_analysis(self, circuit_name: str) -> str:
        """Анализирует трассу."""
        if not circuit_name:
            return " Укажите название трассы"

        circuit_data = self.results_full[
            self.results_full['name_y'].str.contains(circuit_name, case=False, na=False)
        ]

        if circuit_data.empty:
            return f"Трасса '{circuit_name}' не найдена"

        circuit_name_full = circuit_data['name_y'].iloc[0]
        country = circuit_data['country'].iloc[0]

        total_races = len(circuit_data)
        avg_position_change = circuit_data['positionOrder'].mean()


        top_drivers = circuit_data.groupby('full_name').agg({
            'positionOrder': lambda x: (x == 1).sum(),
            'points': 'sum'
        }).reset_index()
        top_drivers.columns = ['Пилот', 'Побед', 'Очков']
        top_drivers = top_drivers.sort_values('Побед', ascending=False).head(5)

        lines = [f"Анализ трассы: {circuit_name_full} ({country})", ""]
        lines.append(f"Всего гонок: {total_races}")
        lines.append(f"Средняя позиция: {avg_position_change:.2f}")
        lines.append("")
        lines.append("Лучшие пилоты на этой трассе:")
        lines.append(f"{'Пилот':<25} {'Побед':<8}")
        lines.append("-" * 35)

        for _, driver in top_drivers.iterrows():
            lines.append(f"{driver['Пилот']:<25} {int(driver['Побед']):<8}")

        return "\n".join(lines)

    def _driver_at_circuit(self, driver_name: str, circuit_name: str) -> str:
        """Анализирует выступления пилота на конкретной трассе."""
        if not driver_name or not circuit_name:
            return "Укажите driver_name и circuit_name"

        driver_circuit_data = self.results_full[
            (self.results_full['full_name'].str.contains(driver_name, case=False, na=False)) &
            (self.results_full['name_y'].str.contains(circuit_name, case=False, na=False))
            ]

        if driver_circuit_data.empty:
            return f" Нет данных о выступлениях {driver_name} на трассе {circuit_name}"

        name = driver_circuit_data['full_name'].iloc[0]
        circuit = driver_circuit_data['name_y'].iloc[0]
        stats = self._calculate_driver_stats(driver_circuit_data)

        lines = [f" {name} на трассе {circuit}", ""]
        lines.append(f"Гонок: {stats.get('races', 0)}")
        lines.append(f"Побед: {stats.get('wins', 0)}")
        lines.append(f"Подиумов: {stats.get('podiums', 0)}")
        lines.append(f"Средняя позиция: {stats.get('avg_position', 0):.2f}")

        last_races = driver_circuit_data.sort_values('year', ascending=False).head(5)
        lines.append("")
        lines.append("Последние гонки:")
        for _, race in last_races.iterrows():
            year = int(race['year'])
            pos = int(race['positionOrder']) if not pd.isna(race['positionOrder']) else '?'
            lines.append(f"  {year}: Позиция {pos}")

        return "\n".join(lines)

    def _season_summary(self, season: int) -> str:
        """Показывает сводку по сезону."""
        if not season:
            return " Укажите season"

        season_data = self.results_full[self.results_full['year'] == season]

        if season_data.empty:
            return f" Сезон {season} не найден в данных"

        champion = season_data[season_data['positionOrder'] == 1].groupby('full_name').size()


        total_races = len(season_data['raceId'].unique())
        total_drivers = len(season_data['driverId'].unique())

        lines = [f"Сезон {season}", ""]
        lines.append(f"Гонок: {total_races}")
        lines.append(f"Пилотов: {total_drivers}")
        lines.append(f"Чемпион: {champion}")


        driver_points = season_data.groupby('full_name')['points'].max().sort_values(ascending=False).head(5)

        lines.append("Топ-5 пилотов по очкам:")
        for i, (driver, points) in enumerate(driver_points.items(), 1):
            lines.append(f"  {i}. {driver}: {points} очков")

        return "\n".join(lines)

    def _search_driver(self, query: str) -> str:
        """Ищет пилота по имени."""
        if not query:
            return "Укажите query"

        matching = self.drivers[
            self.drivers['forename'].str.contains(query, case=False, na=False) |
            self.drivers['surname'].str.contains(query, case=False, na=False)
            ]

        if matching.empty:
            matching = self.results_full[
                self.results_full['full_name'].str.contains(query, case=False, na=False)
            ]['full_name'].unique()

            if len(matching) == 0:
                return f" Пилоты по запросу '{query}' не найдены"

            lines = ["Найденные пилоты:", ""]
            for name in matching[:20]:
                lines.append(f"  • {name}")
        else:
            lines = ["Найденные пилоты:", ""]
            for _, driver in matching.head(20).iterrows():
                name = f"{driver['forename']} {driver['surname']}"
                nationality = driver.get('nationality', 'Неизвестно')
                dob = driver.get('dob', 'Неизвестно')
                lines.append(f"  • {name} ({nationality}, род. {dob})")

        return "\n".join(lines)

    def _top_drivers(self, metric: str = "wins", limit: int = 10) -> str:
        """Показывает топ пилотов по метрике."""
        if metric not in ["wins", "podiums", "points", "fastest_laps"]:
            return "Метрика должна быть: wins, podiums, points, fastest_laps"

        if metric == "wins":
            top = self.results_full[self.results_full['positionOrder'] == 1].groupby('full_name').size()
        elif metric == "podiums":
            top = self.results_full[self.results_full['positionOrder'] <= 3].groupby('full_name').size()
        elif metric == "points":
            top = self.results_full.groupby('full_name')['points'].sum()
        elif metric == "fastest_laps":
            top = self.results_full[self.results_full['rank'] == '1'].groupby('full_name').size()

        top = top.sort_values(ascending=False).head(limit)

        metric_names = {
            "wins": "Побед",
            "podiums": "Подиумов",
            "points": "Очков",
            "fastest_laps": "Лучших кругов"
        }

        lines = [f"Топ-{limit} пилотов по: {metric_names[metric]}", ""]
        lines.append(f"{'Поз':<4} {'Пилот':<30} {'Значение':<10}")
        lines.append("-" * 45)

        for i, (driver, value) in enumerate(top.items(), 1):
            lines.append(f"{i:<4} {driver:<30} {int(value):<10}")

        return "\n".join(lines)

    def _calculate_driver_stats(self, driver_data: pd.DataFrame) -> Dict:
        """Рассчитывает статистику пилота."""
        total_races = len(driver_data)

        if total_races == 0:
            return {}

        wins = (driver_data['positionOrder'] == 1).sum()
        podiums = (driver_data['positionOrder'] <= 3).sum()
        poles = (driver_data['grid'] == 1).sum() if 'grid' in driver_data.columns else 0
        points = driver_data['points'].sum()

        fastest_laps = (driver_data['rank'] == '1').sum() if 'rank' in driver_data.columns else 0

        avg_position = driver_data['positionOrder'].mean()

        points_finishes = (driver_data['positionOrder'] <= 10).sum()

        return {
            "races": total_races,
            "wins": int(wins),
            "podiums": int(podiums),
            "poles": int(poles),
            "points": float(points),
            "fastest_laps": int(fastest_laps),
            "avg_position": avg_position,
            "points_finishes": int(points_finishes),
            "win_rate": (wins / total_races * 100) if total_races > 0 else 0,
            "podium_rate": (podiums / total_races * 100) if total_races > 0 else 0,
        }



if __name__ == "__main__":
    dir_path = str(Path(os.path.abspath(__file__)).parent.parent.parent / "data")
    tool = F1DataAnalysisTool(dir_path)