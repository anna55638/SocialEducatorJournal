import unittest
import sys
import os
from datetime import datetime, timedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from validation_service import ValidationService


class TestValidationOne(unittest.TestCase):
    """Модульное тестирование: один тест — проверка даты в будущем"""

    def test_date_future_should_be_rejected(self):
        """Тест: дата в будущем должна быть отклонена"""
        future_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        is_valid, message = ValidationService.validate_date(future_date)

        self.assertFalse(is_valid)
        self.assertIn("позже текущей", message)

        print(f"\n[Модульный тест] Проверка даты в будущем: {future_date}")
        print(f"Входные данные: {future_date}")
        print(f"Ожидаемый результат: ошибка 'дата не может быть позже текущей'")
        print(f"Фактический результат: '{message}' - тест пройден")


if __name__ == "__main__":
    unittest.main(verbosity=2)