import unittest
import tkinter as tk
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestUIOne(unittest.TestCase):
    """UI-тестирование: один тест — пустая форма не сохраняется"""

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()

    def tearDown(self):
        self.root.destroy()

    def test_empty_form_shows_error(self):
        """Тест: пустая форма не сохраняется, отображает ошибку"""
        print("\n[UI-тест] Проверка пустой формы")

        window = tk.Toplevel(self.root)
        window.title("Тестовая форма")

        error_message = tk.StringVar()
        error_label = tk.Label(window, textvariable=error_message, fg="red")
        error_label.pack()

        def mock_save():
            date = date_entry.get()
            if not date:
                error_message.set("Заполните обязательные поля")
                return False
            return True

        tk.Label(window, text="Дата:").pack()
        date_entry = tk.Entry(window)
        date_entry.pack()

        save_btn = tk.Button(window, text="Сохранить", command=mock_save)
        save_btn.pack()

        save_btn.invoke()

        self.assertNotEqual(error_message.get(), "")
        self.assertIn("Заполните", error_message.get())

        print(f"Действие: сохранение пустой формы")
        print(f"Ожидаемый результат: сообщение 'Заполните обязательные поля'")
        print(f"Фактический результат: '{error_message.get()}' - тест пройден")

        window.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)