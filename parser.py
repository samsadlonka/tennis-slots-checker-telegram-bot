import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging
import os
from dotenv import load_dotenv
# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)



load_dotenv()
SESSION_ID = os.getenv("SESSION_ID")

class TennisSlotsParser:
    def __init__(self):
        self.base_url = "https://kort40.online/api/get-available-times/"
        self.headers = {
            'Accept': 'application/json, text/plain, */*',
            'Accept-Encoding': 'gzip, deflate, br',
            'Accept-Language': 'ru',
            'Cookie': f'csrftoken=lzXRIQrzgnEK5RzLhlLchWdQUiqcOXP8; sessionid={SESSION_ID}',
            'Priority': 'u=3, i',
            'Referer': 'https://kort40.online/reserve',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0.1 Safari/605.1.15'
        }

    def get_dates_for_period(self, start_date: str, days: int = 7) -> List[str]:
        """
        Получает список дат на неделю, начиная с указанной даты.
        
        Args:
            start_date: Дата в формате YYYY-MM-DD
            
        Returns:
            Список дат в формате YYYY-MM-DD
        """
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            dates = []
            for i in range(days):
                date = start + timedelta(days=i)
                dates.append(date.strftime('%Y-%m-%d'))
            return dates
        except ValueError as e:
            logger.error(f"Ошибка в формате даты: {e}")
            return []

    def get_available_slots_for_date(self, date: str) -> Optional[List[int]]:
        """
        Получает доступные слоты для конкретной даты.
        
        Args:
            date: Дата в формате YYYY-MM-DD
            
        Returns:
            Список доступных часов
        """
        url = f"{self.base_url}?date={date}"
        
        try:
            logger.info(f"Запрашиваем слоты для даты: {date}")
            response = requests.get(url, headers=self.headers, timeout=10)
            
            logger.info(f"Статус ответа: {response.status_code}")
            logger.info(f"Заголовки ответа: {dict(response.headers)}")
            
            if response.status_code == 401:
                logger.error("401 Unauthorized - проверьте SESSION_ID и csrftoken")
                logger.error(f"Тело ответа: {response.text}")
                return None
                
            response.raise_for_status()
            
            data = response.json()
            available_hours = data.get('available_hours', [])
            logger.info(f"Найдено {len(available_hours)} доступных слотов для {date}")
            return list(map(lambda x: int(x) + 3, available_hours))  # +3 часа для Московского времени
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка при запросе к API для даты {date}: {e}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Статус ответа: {e.response.status_code}")
                logger.error(f"Тело ответа: {e.response.text}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Ошибка при парсинге JSON для даты {date}: {e}")
            return None
        except Exception as e:
            logger.error(f"Неожиданная ошибка для даты {date}: {e}")
            return None

    def get_available_slots_for_period(self, start_date: str, days: int = 7) -> Optional[List[datetime]]:
        """
        Получает все доступные слоты на указанный период.

        Args:
            start_date: Дата начала периода в формате YYYY-MM-DD
            days: Количество дней для проверки (по умолчанию 7)

        Returns:
            Список datetime объектов с доступными слотами
        """
        dates = self.get_dates_for_period(start_date, days)
        if not dates:
            logger.error("Не удалось получить список дат")
            return []
        
        all_available_slots = []
        
        for date in dates:
            available_hours = self.get_available_slots_for_date(date)

            if available_hours is None:
                logger.error(f"Не удалось получить слоты для даты {date}")
                return None
            for hour in available_hours:
                # Создаем datetime объект для каждого доступного часа
                slot_datetime = datetime.strptime(f"{date} {hour:02d}:00:00", '%Y-%m-%d %H:%M:%S')
                all_available_slots.append(slot_datetime)
        
        # Сортируем слоты по времени
        all_available_slots.sort()
        
        logger.info(f"Всего найдено {len(all_available_slots)} доступных слотов на {days} дней")
        return all_available_slots


def main():
    """
    Основная функция для тестирования парсера.
    """
    parser = TennisSlotsParser()
    
    # Пример использования - получаем слоты на неделю с 15 сентября 2025
    start_date = "2025-09-15"
    
    print("🎾 Парсер свободных слотов теннисного корта")
    print("=" * 50)
    
    # Тестируем разные периоды
    print("\n📅 Слоты на неделю:")
    week_slots = parser.get_available_slots_for_period(start_date, days=7)
    if week_slots is not None:
        print(f"Найдено: {len(week_slots)} слотов")
    else:
        print("Ошибка при получении слотов")

    print("\n📅 Слоты на две недели:")
    two_weeks_slots = parser.get_available_slots_for_period(start_date, days=14)
    if two_weeks_slots is not None:
        print(f"Найдено: {len(two_weeks_slots)} слотов")
    else:
        print("Ошибка при получении слотов")

    print("\n📅 Слоты на месяц:")
    month_slots = parser.get_available_slots_for_period(start_date, days=30)
    if month_slots is not None:
        print(f"Найдено: {len(month_slots)} слотов")
    else:
        print("Ошибка при получении слотов")


if __name__ == "__main__":
    main()
