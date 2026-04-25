# agent.py
from pathlib import Path

from smolagents import CodeAgent, LiteLLMModel, PromptTemplates, ToolCallingAgent
from my_tools.data_analys_tool import F1DataAnalysisTool
from my_tools.F1_API_tool import OpenF1Tool
import os
from dotenv import load_dotenv

load_dotenv()


def create_f1_agent():
    """Создает и настраивает F1 агента с кастомным LLM."""

    model = LiteLLMModel(
        model_id=os.getenv("MODEL_DEFAULT"),
        api_base=os.getenv("OPENAI_BASE_URL"),
        api_key=os.getenv("OPENAI_API_KEY"),
        temperature=0.1,
        max_tokens=8000,
        custom_llm_provider="openai",
    )

    dir_path = str(Path(os.path.abspath(__file__)).parent.parent / "data")
    openf1_tool = OpenF1Tool()
    data_tool = F1DataAnalysisTool(dir_path)

    system_prompt = """Ты — AI-аналитик Формулы 1, эксперт по статистике и истории гонок.

    Твои возможности:
    - Анализируешь исторические данные F1 с 1950 по 2024 год
    - Получаешь актуальные результаты гонок через OpenF1 API (с 2023 года)
    - Сравниваешь пилотов, команды, трассы
    - Находишь интересные статистические факты

    Инструменты:
    1. openf1_api - актуальные данные о гонках (с 2023 года)
       - Результаты гонок, расписание, положение в чемпионате
       - Поиск пилотов

    2. f1_data_analysis - историческая статистика (1950-2024)
       - Сравнение пилотов, карьерная статистика
       - Анализ трасс, топы по разным метрикам
       - Сводки по сезонам

    Правила работы:
    1. ВСЕГДА используй инструменты для получения фактических данных
    2. Если данных нет в одном источнике, пробуй другой
    3. Форматируй ответы красиво, используй эмодзи
    4. Если данные противоречивы, объясни почему
    5. Добавляй интересный контекст к ответам
    6. Если спрашивают про сравнение, показывай ТАБЛИЦУ
    7. Для сезонов 2023+ используй OpenF1 API
    8. Для исторических данных используй f1_data_analysis
    """

  # Может называться по-другому в твоей версии

    agent = ToolCallingAgent(
        tools=[openf1_tool, data_tool],
        model=model,
        max_steps=2,  # Максимум 2 шага — вызвать инструмент и ответить
    )




    try:
        agent.prompt_templates["system_prompt"] = system_prompt
    except:
        try:
            agent.system_prompt = system_prompt
            print("Системынй промт установлен")
        except:
            print(" Не удалось установить system_prompt, используются дефолтные настройки")

    return agent


def run_interactive(agent):
    """Запускает интерактивный режим общения с агентом."""

    print("=" * 70)
    print("F1 Strategy Analyst — AI-эксперт по Формуле 1")
    print("=" * 70)
    print("\nЗадайте вопрос или введите 'exit' для выхода\n")

    examples = [
        "Сравни Ферстаппена и Хэмилтона в сезоне 2023",
        "Кто выиграл Гран-при Монако 2023?",
        "Покажи топ-5 пилотов по победам за всю историю",
        "Какая статистика у Айртона Сенны?",
        "Расписание сезона 2024",
        "Сравни выступления на трассах Монако и Монца",
    ]

    print("Примеры вопросов:")
    for i, example in enumerate(examples, 1):
        print(f"  {i}. {example}")
    print()

    while True:
        try:
            user_input = input("\nВаш вопрос: ").strip()

            if user_input.lower() in ['exit', 'quit', 'выход']:
                print("\nДо свидания!")
                break

            if not user_input:
                continue

            print("\nАнализирую...")

            result = agent.run(user_input)

            print("\n" + "=" * 70)
            print("Ответ:")
            print("=" * 70)
            print(result)
            print("=" * 70)

        except KeyboardInterrupt:
            print("\n\nПрервано пользователем")
            break
        except Exception as e:
            print(f"\n Ошибка: {str(e)}")
            print("Попробуйте переформулировать вопрос")

if __name__ == "__main__":
    import sys

    print("Запуск F1 Strategy Analyst с Qwen 3.5...")
    agent = create_f1_agent()

    if len(sys.argv) > 1:
        mode = sys.argv[1]
        run_interactive(agent)
    else:
        run_interactive(agent)