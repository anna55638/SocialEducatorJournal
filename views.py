import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class MainView:
    """Главное окно приложения"""

    def __init__(self, root, db, journal_manager, archive_manager):
        self.root = root
        self.db = db
        self.journal_manager = journal_manager
        self.archive_manager = archive_manager

        self.root.title("Модуль ведения журналов социального педагога")
        self.root.geometry("400x300")
        self.root.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self):
        """Создание виджетов главного окна"""
        title_label = tk.Label(self.root, text="Модуль ведения журналов", font=("Arial", 16, "bold"))
        title_label.pack(pady=20)

        buttons = [
            ("Журнал консультаций", self.open_consultations),
            ("Журнал диагностики", self.open_diagnostics),
            ("Журнал профилактики", self.open_prevention),
            ("Журнал коррекционной работы", self.open_correction),
        ]

        for text, command in buttons:
            btn = tk.Button(self.root, text=text, width=30, height=2, command=command)
            btn.pack(pady=5)

    def open_consultations(self):
        ConsultationsView(tk.Toplevel(self.root), self.db, self.journal_manager)

    def open_diagnostics(self):
        DiagnosticsView(tk.Toplevel(self.root), self.db, self.journal_manager)

    def open_prevention(self):
        PreventionView(tk.Toplevel(self.root), self.db, self.journal_manager)

    def open_correction(self):
        CorrectionView(tk.Toplevel(self.root), self.db, self.journal_manager)


class BaseJournalView:
    """Базовый класс для журналов"""

    def __init__(self, window, db, journal_manager, record_type, title, columns):
        self.window = window
        self.db = db
        self.journal_manager = journal_manager
        self.record_type = record_type

        self.window.title(title)
        self.window.geometry("900x500")

        self.columns = columns
        self.current_records = []
        self.filter_start_date = tk.StringVar()
        self.filter_end_date = tk.StringVar()
        self.filter_class = tk.StringVar()

        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        """Создание виджетов (фильтры, кнопки, таблица)"""
        # Панель фильтрации
        filter_frame = tk.Frame(self.window)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(filter_frame, text="Класс:").pack(side=tk.LEFT, padx=5)
        class_combo = ttk.Combobox(filter_frame, textvariable=self.filter_class, width=10)
        class_combo['values'] = [''] + self.db.get_classes()
        class_combo.pack(side=tk.LEFT, padx=5)

        tk.Label(filter_frame, text="Дата от:").pack(side=tk.LEFT, padx=5)
        tk.Entry(filter_frame, textvariable=self.filter_start_date, width=12).pack(side=tk.LEFT, padx=5)

        tk.Label(filter_frame, text="до:").pack(side=tk.LEFT, padx=5)
        tk.Entry(filter_frame, textvariable=self.filter_end_date, width=12).pack(side=tk.LEFT, padx=5)

        tk.Button(filter_frame, text="Применить", command=self.apply_filter).pack(side=tk.LEFT, padx=10)
        tk.Button(filter_frame, text="Сбросить", command=self.reset_filter).pack(side=tk.LEFT)

        # Кнопки управления записями
        btn_frame = tk.Frame(self.window)
        btn_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Button(btn_frame, text="Создать", command=self.create_record).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Редактировать", command=self.edit_record).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Удалить", command=self.delete_record).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Архивировать", command=self.archive_record).pack(side=tk.LEFT, padx=5)

        # Таблица записей
        tree_frame = tk.Frame(self.window)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        scroll_y = tk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_x = tk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)

        self.tree = ttk.Treeview(tree_frame, columns=self.columns, show="headings",
                                  yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        for col in self.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

    def apply_filter(self):
        self.refresh()

    def reset_filter(self):
        self.filter_class.set("")
        self.filter_start_date.set("")
        self.filter_end_date.set("")
        self.refresh()

    def refresh(self):
        """Обновление таблицы"""
        records = self.db.get_journal_records(
            record_type=self.record_type,
            start_date=self.filter_start_date.get() or None,
            end_date=self.filter_end_date.get() or None,
            class_name=self.filter_class.get() or None
        )
        self.current_records = records
        self._update_table(records)

    def _update_table(self, records):
        """Обновление данных в таблице"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in records:
            self._insert_record(record)

    def _insert_record(self, record):
        """Вставка записи в таблицу (переопределяется в наследниках)"""
        pass

    def get_selected_record_id(self):
        """Получение ID выбранной записи"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите запись")
            return None
        return int(selection[0])

    def create_record(self):
        pass

    def edit_record(self):
        pass

    def delete_record(self):
        record_id = self.get_selected_record_id()
        if not record_id:
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту запись?"):
            self.journal_manager.delete_record(record_id)
            self.refresh()
            messagebox.showinfo("Успех", "Запись удалена")

    def archive_record(self):
        record_id = self.get_selected_record_id()
        if not record_id:
            return

        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите заархивировать эту запись?"):
            self.journal_manager.archive_record(record_id)
            self.refresh()
            messagebox.showinfo("Успех", "Запись заархивирована")


class ConsultationsView(BaseJournalView):
    """Журнал консультаций"""

    def __init__(self, window, db, journal_manager):
        columns = ["ID", "Дата", "Ученик", "Класс", "ФИО родителя", "Тематика", "Решение", "Результат"]
        super().__init__(window, db, journal_manager, "consultation", "Журнал консультаций", columns)

    def _insert_record(self, record):
        self.tree.insert("", "end", iid=record['id'], values=(
            record['id'], record['record_date'], record.get('student_name', ''), 
            record.get('class_name', ''), record.get('parent_name', ''),
            record.get('content', '')[:30], record.get('result', '')
        ))

    def create_record(self):
        ConsultationForm(tk.Toplevel(self.window), self.db, self.journal_manager, self.refresh)

    def edit_record(self):
        record_id = self.get_selected_record_id()
        if record_id:
            record = self.db.get_record_by_id(record_id)
            ConsultationForm(tk.Toplevel(self.window), self.db, self.journal_manager, self.refresh, record)


class DiagnosticsView(BaseJournalView):
    """Журнал диагностики"""

    def __init__(self, window, db, journal_manager):
        columns = ["ID", "Дата", "Ученик/Класс", "Форма", "Кол-во участников", "Тематика", "Результат"]
        super().__init__(window, db, journal_manager, "diagnostics", "Журнал диагностики", columns)

    def _insert_record(self, record):
        student_or_class = record.get('student_name', '') or record.get('class_name', '')
        self.tree.insert("", "end", iid=record['id'], values=(
            record['id'], record['record_date'], student_or_class,
            record.get('diagnostic_form', ''), record.get('participants_count', ''),
            record.get('content', '')[:30], record.get('result', '')
        ))

    def create_record(self):
        DiagnosticsForm(tk.Toplevel(self.window), self.db, self.journal_manager, self.refresh)

    def edit_record(self):
        record_id = self.get_selected_record_id()
        if record_id:
            record = self.db.get_record_by_id(record_id)
            DiagnosticsForm(tk.Toplevel(self.window), self.db, self.journal_manager, self.refresh, record)


class PreventionView(BaseJournalView):
    """Журнал профилактики"""

    def __init__(self, window, db, journal_manager):
        columns = ["ID", "Дата", "Класс", "Тема", "Кол-во присутствующих", "Результат"]
        super().__init__(window, db, journal_manager, "prevention", "Журнал профилактики", columns)

    def _insert_record(self, record):
        self.tree.insert("", "end", iid=record['id'], values=(
            record['id'], record['record_date'], record.get('class_name', ''),
            record.get('theme', ''), record.get('present_count', ''), record.get('result', '')
        ))

    def create_record(self):
        PreventionForm(tk.Toplevel(self.window), self.db, self.journal_manager, self.refresh)

    def edit_record(self):
        record_id = self.get_selected_record_id()
        if record_id:
            record = self.db.get_record_by_id(record_id)
            PreventionForm(tk.Toplevel(self.window), self.db, self.journal_manager, self.refresh, record)


class CorrectionView(BaseJournalView):
    """Журнал коррекционной работы"""

    def __init__(self, window, db, journal_manager):
        columns = ["ID", "Дата", "Ученик", "Класс", "Причина/тема", "Результат/динамика"]
        super().__init__(window, db, journal_manager, "correction", "Журнал коррекционной работы", columns)

    def _insert_record(self, record):
        self.tree.insert("", "end", iid=record['id'], values=(
            record['id'], record['record_date'], record.get('student_name', ''),
            record.get('class_name', ''), record.get('reason_topic', ''),
            record.get('result', '')
        ))

    def create_record(self):
        CorrectionForm(tk.Toplevel(self.window), self.db, self.journal_manager, self.refresh)

    def edit_record(self):
        record_id = self.get_selected_record_id()
        if record_id:
            record = self.db.get_record_by_id(record_id)
            CorrectionForm(tk.Toplevel(self.window), self.db, self.journal_manager, self.refresh, record)


class ConsultationForm:
    """Форма создания/редактирования консультации"""

    def __init__(self, window, db, journal_manager, refresh_callback, record=None):
        self.window = window
        self.db = db
        self.journal_manager = journal_manager
        self.refresh_callback = refresh_callback
        self.record = record

        self.window.title("Редактирование консультации" if record else "Создание консультации")
        self.window.geometry("400x500")
        self.window.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self):
        students = self.db.get_all_students()
        student_names = [f"{s['full_name']} ({s['class_name']})" for s in students]
        self.student_map = {f"{s['full_name']} ({s['class_name']})": s['id'] for s in students}
        self.class_map = {s['id']: s['class_name'] for s in students}

        fields = [
            ("Дата (ГГГГ-ММ-ДД):", "date"),
            ("Ученик:", "student", student_names),
            ("ФИО родителя:", "parent_name"),
            ("Тематика обращения:", "topic"),
            ("Принятое решение:", "decision"),
            ("Рекомендации (опционально):", "recommendations"),
            ("Результат:", "result"),
        ]

        self.entries = {}
        row = 0

        for label, field, *extra in fields:
            tk.Label(self.window, text=label).grid(row=row, column=0, padx=10, pady=5, sticky="e")
            if extra and isinstance(extra[0], list):
                self.entries[field] = ttk.Combobox(self.window, values=extra[0], width=30)
                self.entries[field].bind('<<ComboboxSelected>>', self._on_student_select)
            else:
                self.entries[field] = tk.Entry(self.window, width=32)
            self.entries[field].grid(row=row, column=1, padx=10, pady=5)
            row += 1

        # Заполнение при редактировании
        if self.record:
            self._fill_form()

        # Кнопки
        btn_frame = tk.Frame(self.window)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=10)

    def _on_student_select(self, event):
        selected = self.entries['student'].get()
        if selected in self.student_map:
            student_id = self.student_map[selected]
            class_name = self.class_map.get(student_id, '')
            self.class_var.set(class_name) if hasattr(self, 'class_var') else None

    def _fill_form(self):
        self.entries['date'].insert(0, self.record['record_date'])
        student_name = self.record.get('student_name', '')
        class_name = self.record.get('class_name', '')
        if student_name:
            self.entries['student'].set(f"{student_name} ({class_name})")
        self.entries['parent_name'].insert(0, self.record.get('parent_name', ''))
        self.entries['topic'].insert(0, self.record.get('content', ''))
        self.entries['decision'].insert(0, self.record.get('decision', ''))
        self.entries['recommendations'].insert(0, self.record.get('recommendations', ''))
        self.entries['result'].insert(0, self.record.get('result', ''))

    def save(self):
        data = {
            'record_date': self.entries['date'].get(),
            'student_id': self.student_map.get(self.entries['student'].get(), None),
            'parent_name': self.entries['parent_name'].get(),
            'content': self.entries['topic'].get(),
            'result': self.entries['result'].get(),
            'recommendations': self.entries['recommendations'].get(),
            'class_name': None
        }

        if self.record:
            success, message = self.journal_manager.edit_record(
                self.record['id'], "consultation", data
            )
        else:
            success, message = self.journal_manager.create_record("consultation", data)

        if success:
            messagebox.showinfo("Успех", message)
            self.refresh_callback()
            self.window.destroy()
        else:
            messagebox.showerror("Ошибка", message)


class DiagnosticsForm:
    """Форма создания/редактирования диагностики"""

    def __init__(self, window, db, journal_manager, refresh_callback, record=None):
        self.window = window
        self.db = db
        self.journal_manager = journal_manager
        self.refresh_callback = refresh_callback
        self.record = record

        self.window.title("Редактирование диагностики" if record else "Создание диагностики")
        self.window.geometry("400x450")
        self.window.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self):
        forms = ["тестирование", "наблюдение", "анкетирование", "беседа"]
        classes = [''] + self.db.get_classes()

        fields = [
            ("Дата (ГГГГ-ММ-ДД):", "date"),
            ("Форма проведения:", "diagnostic_form", forms),
            ("Категория участников:", "category"),
            ("Количество участников:", "participants_count"),
            ("Тематика диагностики:", "topic"),
            ("Результат:", "result"),
        ]

        self.entries = {}
        row = 0

        for label, field, *extra in fields:
            tk.Label(self.window, text=label).grid(row=row, column=0, padx=10, pady=5, sticky="e")
            if extra and isinstance(extra[0], list):
                self.entries[field] = ttk.Combobox(self.window, values=extra[0], width=30)
            else:
                self.entries[field] = tk.Entry(self.window, width=32)
            self.entries[field].grid(row=row, column=1, padx=10, pady=5)
            row += 1

        if self.record:
            self._fill_form()

        btn_frame = tk.Frame(self.window)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=10)

    def _fill_form(self):
        self.entries['date'].insert(0, self.record['record_date'])
        self.entries['diagnostic_form'].set(self.record.get('diagnostic_form', ''))
        self.entries['category'].insert(0, self.record.get('category', ''))
        self.entries['participants_count'].insert(0, self.record.get('participants_count', ''))
        self.entries['topic'].insert(0, self.record.get('content', ''))
        self.entries['result'].insert(0, self.record.get('result', ''))

    def save(self):
        data = {
            'record_date': self.entries['date'].get(),
            'diagnostic_form': self.entries['diagnostic_form'].get(),
            'content': self.entries['topic'].get(),
            'participants_count': self.entries['participants_count'].get(),
            'result': self.entries['result'].get(),
            'category': self.entries['category'].get()
        }

        if self.record:
            success, message = self.journal_manager.edit_record(
                self.record['id'], "diagnostics", data
            )
        else:
            success, message = self.journal_manager.create_record("diagnostics", data)

        if success:
            messagebox.showinfo("Успех", message)
            self.refresh_callback()
            self.window.destroy()
        else:
            messagebox.showerror("Ошибка", message)


class PreventionForm:
    """Форма создания/редактирования профилактики"""

    def __init__(self, window, db, journal_manager, refresh_callback, record=None):
        self.window = window
        self.db = db
        self.journal_manager = journal_manager
        self.refresh_callback = refresh_callback
        self.record = record

        self.window.title("Редактирование профилактики" if record else "Создание профилактики")
        self.window.geometry("400x400")
        self.window.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self):
        classes = self.db.get_classes()

        fields = [
            ("Дата (ГГГГ-ММ-ДД):", "date"),
            ("Класс:", "class_name", classes),
            ("Тема мероприятия:", "theme"),
            ("Количество присутствующих:", "present_count"),
            ("Результат:", "result"),
        ]

        self.entries = {}
        row = 0

        for label, field, *extra in fields:
            tk.Label(self.window, text=label).grid(row=row, column=0, padx=10, pady=5, sticky="e")
            if extra:
                self.entries[field] = ttk.Combobox(self.window, values=extra[0], width=30)
            else:
                self.entries[field] = tk.Entry(self.window, width=32)
            self.entries[field].grid(row=row, column=1, padx=10, pady=5)
            row += 1

        if self.record:
            self._fill_form()

        btn_frame = tk.Frame(self.window)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=10)

    def _fill_form(self):
        self.entries['date'].insert(0, self.record['record_date'])
        self.entries['class_name'].set(self.record.get('class_name', ''))
        self.entries['theme'].insert(0, self.record.get('theme', ''))
        self.entries['present_count'].insert(0, self.record.get('present_count', ''))
        self.entries['result'].insert(0, self.record.get('result', ''))

    def save(self):
        data = {
            'record_date': self.entries['date'].get(),
            'class_name': self.entries['class_name'].get(),
            'theme': self.entries['theme'].get(),
            'present_count': self.entries['present_count'].get(),
            'result': self.entries['result'].get()
        }

        if self.record:
            success, message = self.journal_manager.edit_record(
                self.record['id'], "prevention", data
            )
        else:
            success, message = self.journal_manager.create_record("prevention", data)

        if success:
            messagebox.showinfo("Успех", message)
            self.refresh_callback()
            self.window.destroy()
        else:
            messagebox.showerror("Ошибка", message)


class CorrectionForm:
    """Форма создания/редактирования коррекционной работы"""

    def __init__(self, window, db, journal_manager, refresh_callback, record=None):
        self.window = window
        self.db = db
        self.journal_manager = journal_manager
        self.refresh_callback = refresh_callback
        self.record = record

        self.window.title("Редактирование коррекционной работы" if record else "Создание коррекционной работы")
        self.window.geometry("400x450")
        self.window.resizable(False, False)

        self._create_widgets()

    def _create_widgets(self):
        students = self.db.get_all_students()
        student_names = [f"{s['full_name']} ({s['class_name']})" for s in students]
        self.student_map = {f"{s['full_name']} ({s['class_name']})": s['id'] for s in students}

        fields = [
            ("Дата (ГГГГ-ММ-ДД):", "date"),
            ("Ученик:", "student", student_names),
            ("Причина обращения/тема занятия:", "reason_topic"),
            ("Результат/динамика:", "result"),
        ]

        self.entries = {}
        row = 0

        for label, field, *extra in fields:
            tk.Label(self.window, text=label).grid(row=row, column=0, padx=10, pady=5, sticky="e")
            if extra and isinstance(extra[0], list):
                self.entries[field] = ttk.Combobox(self.window, values=extra[0], width=30)
            else:
                self.entries[field] = tk.Entry(self.window, width=32)
            self.entries[field].grid(row=row, column=1, padx=10, pady=5)
            row += 1

        if self.record:
            self._fill_form()

        btn_frame = tk.Frame(self.window)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Сохранить", command=self.save).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Отмена", command=self.window.destroy).pack(side=tk.LEFT, padx=10)

    def _fill_form(self):
        self.entries['date'].insert(0, self.record['record_date'])
        student_name = self.record.get('student_name', '')
        class_name = self.record.get('class_name', '')
        if student_name:
            self.entries['student'].set(f"{student_name} ({class_name})")
        self.entries['reason_topic'].insert(0, self.record.get('reason_topic', ''))
        self.entries['result'].insert(0, self.record.get('result', ''))

    def save(self):
        data = {
            'record_date': self.entries['date'].get(),
            'student_id': self.student_map.get(self.entries['student'].get(), None),
            'reason_topic': self.entries['reason_topic'].get(),
            'result': self.entries['result'].get()
        }

        if self.record:
            success, message = self.journal_manager.edit_record(
                self.record['id'], "correction", data
            )
        else:
            success, message = self.journal_manager.create_record("correction", data)

        if success:
            messagebox.showinfo("Успех", message)
            self.refresh_callback()
            self.window.destroy()
        else:
            messagebox.showerror("Ошибка", message)