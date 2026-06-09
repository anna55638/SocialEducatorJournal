import unittest
import tempfile
import shutil
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import Database
from journal_manager import JournalManager


class TestIntegrationOne(unittest.TestCase):
    """Интеграционное тестирование: один тест — создание консультации"""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, 'test.db')
        self.db = Database(self.db_path)
        self.manager = JournalManager(self.db)

        # Добавляем тестового ученика
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO Students (full_name, class_name, birth_date, parent_name, status)
            VALUES (?, ?, ?, ?, 'active')
        ''', ("Тестовый Ученик", "5А", "2012-01-01", "Тестовый Родитель"))
        self.student_id = cursor.lastrowid
        conn.commit()
        conn.close()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_create_consultation_success(self):
        """Тест: создание консультации через бизнес-логику"""
        print("\n[Интеграционный тест] Создание консультации")

        # Очищаем таблицу
        conn = self.db._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Journal")
        conn.commit()
        conn.close()

        data = {
            'record_date': '2026-06-01',
            'student_id': self.student_id,
            'parent_name': 'Иванова М.И.',
            'content': 'Проблемы с математикой',
            'result': 'Рекомендации даны'
        }
        success, message = self.manager.create_record("consultation", data)

        self.assertTrue(success)
        records = self.db.get_journal_records(record_type="consultation")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['content'], 'Проблемы с математикой')

        print(f"Входные данные: consultation")
        print(f"Ожидаемый результат: запись создана, ID > 0")
        print(f"Фактический результат: {message} - тест пройден")


if __name__ == "__main__":
    unittest.main(verbosity=2)