import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from journal_manager import JournalManager
from validation_service import ValidationService


class BaseForm:
    def __init__(self, parent, title, fields, on_save, initial_values=None):
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("500x550")
        self.window.configure(bg="#f5f5f5")
        self.window.resizable(False, False)
        self.on_save = on_save
        self.entries = {}
        self.initial_values = initial_values or {}

        self._create_widgets(fields)

    def _create_widgets(self, fields):
        main_frame = tk.Frame(self.window, bg="#f5f5f5")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        row = 0
        for label, field, widget_type, values in fields:
            tk.Label(main_frame, text=label, font=("Segoe UI", 10), bg="#f5f5f5", anchor="e").grid(
                row=row, column=0, padx=10, pady=8, sticky="e")

            if widget_type == "entry":
                self.entries[field] = tk.Entry(main_frame, font=("Segoe UI", 10), width=28)
            elif widget_type == "combobox":
                self.entries[field] = ttk.Combobox(main_frame, values=values, font=("Segoe UI", 10), width=25)
            elif widget_type == "text":
                self.entries[field] = tk.Text(main_frame, font=("Segoe UI", 10), width=28, height=3)
                self.entries[field].config(wrap=tk.WORD)

            if field in self.initial_values and self.initial_values[field]:
                if widget_type == "text":
                    self.entries[field].insert("1.0", str(self.initial_values[field]))
                else:
                    self.entries[field].insert(0, str(self.initial_values[field]))

            self.entries[field].grid(row=row, column=1, padx=10, pady=8, sticky="w")
            row += 1

        btn_frame = tk.Frame(main_frame, bg="#f5f5f5")
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)

        tk.Button(btn_frame, text="Сохранить", command=self._save, font=("Segoe UI", 10),
                  bg="#4CAF50", fg="white", padx=20, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Отмена", command=self.window.destroy, font=("Segoe UI", 10),
                  bg="#f44336", fg="white", padx=20, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=10)

    def _save(self):
        data = {}
        for k, v in self.entries.items():
            if isinstance(v, tk.Text):
                data[k] = v.get("1.0", tk.END).strip()
            else:
                data[k] = v.get()
        self.on_save(data)
        self.window.destroy()


class JournalView:
    def __init__(self, window, title, columns, db, journal_manager, record_type, form_fields, form_title, parent_callback):
        self.window = window
        self.window.title(title)
        self.window.geometry("1150x650")
        self.window.configure(bg="#f0f0f0")
        self.db = db
        self.journal_manager = journal_manager
        self.record_type = record_type
        self.form_fields = form_fields
        self.form_title = form_title
        self.parent_callback = parent_callback
        self.show_archived = False
        self.sort_reverse = True
        self.current_records = []
        self.columns = columns
        self.students = {f"{s['full_name']} ({s['class_name']})": s['id'] for s in db.get_all_students()}
        self.students_reverse = {v: k for k, v in self.students.items()}

        self.filter_class = tk.StringVar()
        self.filter_start = tk.StringVar()
        self.filter_end = tk.StringVar()

        self._create_widgets()
        self.refresh()

    def _create_widgets(self):
        # Верхняя панель с кнопкой "Назад"
        top_frame = tk.Frame(self.window, bg="#2c3e50", height=50)
        top_frame.pack(fill=tk.X)
        top_frame.pack_propagate(False)

        tk.Button(top_frame, text="← Назад", command=self._go_back, font=("Segoe UI", 10),
                  bg="#e74c3c", fg="white", padx=15, pady=5, cursor="hand2",
                  activebackground="#c0392b").pack(side=tk.LEFT, padx=10, pady=5)

        tk.Label(top_frame, text=self.window.title(), font=("Segoe UI", 14, "bold"),
                 bg="#2c3e50", fg="white").pack(side=tk.LEFT, padx=20)

        # Панель фильтров
        filter_frame = tk.Frame(self.window, bg="#e0e0e0", padx=10, pady=10)
        filter_frame.pack(fill=tk.X)

        tk.Label(filter_frame, text="Класс:", bg="#e0e0e0", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)
        class_combo = ttk.Combobox(filter_frame, textvariable=self.filter_class, width=12, font=("Segoe UI", 10))
        class_combo['values'] = [''] + self.db.get_classes()
        class_combo.pack(side=tk.LEFT, padx=5)

        tk.Label(filter_frame, text="Дата от:", bg="#e0e0e0", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)
        tk.Entry(filter_frame, textvariable=self.filter_start, width=12, font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)

        tk.Label(filter_frame, text="до:", bg="#e0e0e0", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)
        tk.Entry(filter_frame, textvariable=self.filter_end, width=12, font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)

        tk.Button(filter_frame, text="🔍 Применить", command=self.refresh, bg="#2196F3", fg="white",
                  font=("Segoe UI", 9), padx=10, cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(filter_frame, text="🔄 Сбросить", command=self._reset_filter, bg="#9E9E9E", fg="white",
                  font=("Segoe UI", 9), padx=10, cursor="hand2").pack(side=tk.LEFT, padx=5)

        # Кнопка показа архива
        self.archive_btn = tk.Button(filter_frame, text="📦 Показать архив", command=self._toggle_archive,
                                      bg="#FF9800", fg="white", font=("Segoe UI", 9), padx=10, cursor="hand2")
        self.archive_btn.pack(side=tk.LEFT, padx=10)

        # Кнопка сортировки по дате
        self.sort_btn = tk.Button(filter_frame, text="📅 Сортировка: новые сверху", command=self._toggle_sort,
                                   bg="#607D8B", fg="white", font=("Segoe UI", 9), padx=10, cursor="hand2")
        self.sort_btn.pack(side=tk.LEFT, padx=5)

        # Кнопки управления
        btn_frame = tk.Frame(self.window, bg="#f0f0f0", pady=10)
        btn_frame.pack(fill=tk.X)

        buttons = [
            ("➕ Создать", self.create_record, "#4CAF50"),
            ("✏ Редактировать", self.edit_record, "#2196F3"),
            ("🗑 Удалить", self.delete_record, "#f44336"),
            ("📦 Архивировать", self.archive_record, "#FF9800"),
            ("📁 Архивировать всё", self.archive_all_filtered, "#795548"),
            ("🔄 Разархивировать", self.unarchive_record, "#00BCD4"),
            ("🔄 Разархивировать всё", self.unarchive_all_filtered, "#009688"),
        ]

        for text, cmd, color in buttons:
            tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white", font=("Segoe UI", 9),
                      padx=12, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=3)

        # Таблица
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
            self.tree.column(col, width=120)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

    def _go_back(self):
        self.window.destroy()
        if self.parent_callback:
            self.parent_callback()

    def _toggle_archive(self):
        self.show_archived = not self.show_archived
        if self.show_archived:
            self.archive_btn.config(text="📂 Скрыть архив", bg="#E65100")
        else:
            self.archive_btn.config(text="📦 Показать архив", bg="#FF9800")
        self.refresh()

    def _toggle_sort(self):
        self.sort_reverse = not self.sort_reverse
        if self.sort_reverse:
            self.sort_btn.config(text="📅 Сортировка: новые сверху")
        else:
            self.sort_btn.config(text="📅 Сортировка: старые сверху")
        self.refresh()

    def _reset_filter(self):
        self.filter_class.set("")
        self.filter_start.set("")
        self.filter_end.set("")
        self.refresh()

    def refresh(self):
        records = self.db.get_journal_records(
            record_type=self.record_type,
            start_date=self.filter_start.get() or None,
            end_date=self.filter_end.get() or None,
            class_name=self.filter_class.get() or None,
            include_archived=self.show_archived
        )
        records.sort(key=lambda x: x.get('record_date', ''), reverse=self.sort_reverse)
        self.current_records = records
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in records:
            self._insert_record(r)

    def _insert_record(self, record):
        raise NotImplementedError

    def get_selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Предупреждение", "Выберите запись")
            return None
        return int(sel[0])

    def get_record_for_edit(self, record_id):
        return self.db.get_record_by_id(record_id)

    def create_record(self):
        def on_save(data):
            data['record_date'] = data.get('date', '')
            data['student_id'] = self.students.get(data.get('student_name', ''))
            if 'date' in data:
                del data['date']
            if 'student_name' in data:
                del data['student_name']
            success, msg = self.journal_manager.create_record(self.record_type, data)
            messagebox.showinfo("Результат", msg)
            if success:
                self.refresh()
        BaseForm(self.window, f"Создание {self.form_title}", self.form_fields, on_save)

    def edit_record(self):
        record_id = self.get_selected_id()
        if not record_id:
            return
        record = self.get_record_for_edit(record_id)
        if not record:
            return

        initial = {}
        for field_name in [f[1] for f in self.form_fields if f[1] != 'date']:
            if field_name in record and record[field_name]:
                initial[field_name] = record[field_name]
        if 'date' in [f[1] for f in self.form_fields]:
            initial['date'] = record.get('record_date', '')
        if 'student_name' in initial:
            student_id = record.get('student_id')
            if student_id and student_id in self.students_reverse:
                initial['student_name'] = self.students_reverse[student_id]

        def on_save(data):
            data['record_date'] = data.get('date', '')
            data['student_id'] = self.students.get(data.get('student_name', ''))
            if 'date' in data:
                del data['date']
            if 'student_name' in data:
                del data['student_name']
            success, msg = self.journal_manager.edit_record(record_id, self.record_type, data)
            messagebox.showinfo("Результат", msg)
            if success:
                self.refresh()

        BaseForm(self.window, f"Редактирование {self.form_title}", self.form_fields, on_save, initial)

    def delete_record(self):
        record_id = self.get_selected_id()
        if not record_id:
            return
        if messagebox.askyesno("Подтверждение", "Удалить запись?\nЭто действие нельзя отменить!"):
            success, msg = self.journal_manager.delete_record(record_id)
            messagebox.showinfo("Результат", msg)
            if success:
                self.refresh()

    def archive_record(self):
        record_id = self.get_selected_id()
        if not record_id:
            return
        if messagebox.askyesno("Подтверждение", "Заархивировать запись?"):
            success, msg = self.journal_manager.archive_record(record_id)
            messagebox.showinfo("Результат", msg)
            if success:
                self.refresh()

    def unarchive_record(self):
        """Разархивировать выбранную запись"""
        record_id = self.get_selected_id()
        if not record_id:
            return
        if messagebox.askyesno("Подтверждение", "Восстановить запись из архива?"):
            success, msg = self.journal_manager.unarchive_record(record_id)
            messagebox.showinfo("Результат", msg)
            if success:
                self.refresh()

    def archive_all_filtered(self):
        """Архивирует все записи текущего журнала с учётом фильтров"""
        if not self.current_records:
            messagebox.showwarning("Предупреждение", "Нет записей для архивации")
            return

        count = len(self.current_records)
        if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите заархивировать ВСЕ записи ({count} шт.) в этом журнале?\n\nЭто действие нельзя отменить!", icon="warning"):
            success_count = 0
            for record in self.current_records:
                success, msg = self.journal_manager.archive_record(record['id'])
                if success:
                    success_count += 1

            if success_count == count:
                messagebox.showinfo("Успех", f"Все {count} записей успешно заархивированы")
            else:
                messagebox.showwarning("Частичный успех", f"Архивировано {success_count} из {count} записей")
            self.refresh()

    def unarchive_all_filtered(self):
        """Разархивирует все записи текущего журнала с учётом фильтров"""
        if not self.current_records:
            messagebox.showwarning("Предупреждение", "Нет записей для разархивации")
            return

        count = len(self.current_records)
        if messagebox.askyesno("Подтверждение", f"Вы уверены, что хотите восстановить ВСЕ записи ({count} шт.) из архива?"):
            success_count = 0
            for record in self.current_records:
                success, msg = self.journal_manager.unarchive_record(record['id'])
                if success:
                    success_count += 1

            if success_count == count:
                messagebox.showinfo("Успех", f"Все {count} записей успешно восстановлены")
            else:
                messagebox.showwarning("Частичный успех", f"Восстановлено {success_count} из {count} записей")
            self.refresh()


class ConsultationsView(JournalView):
    def __init__(self, window, db, journal_manager, parent_callback):
        columns = ["ID", "Дата", "Ученик", "Класс", "ФИО родителя", "Тема", "Результат"]
        students = db.get_all_students()
        student_list = [f"{s['full_name']} ({s['class_name']})" for s in students]
        fields = [
            ("Дата (ГГГГ-ММ-ДД)", "date", "entry", []),
            ("Ученик", "student_name", "combobox", student_list),
            ("ФИО родителя", "parent_name", "entry", []),
            ("Тематика обращения", "content", "text", []),
            ("Результат", "result", "entry", []),
        ]
        super().__init__(window, "Журнал консультаций", columns, db, journal_manager,
                         "consultation", fields, "консультации", parent_callback)

    def _insert_record(self, record):
        class_name = record.get('class_name', '')
        if not class_name and record.get('student_id'):
            student = self.db.get_student_by_id(record.get('student_id'))
            class_name = student.get('class_name', '') if student else ''
        self.tree.insert("", "end", iid=record['id'], values=(
            record['id'], record['record_date'], record.get('student_name', ''),
            class_name, record.get('parent_name', ''),
            (record.get('content', '')[:40]) + ("..." if len(record.get('content', '')) > 40 else ""),
            record.get('result', '')
        ))


class DiagnosticsView(JournalView):
    def __init__(self, window, db, journal_manager, parent_callback):
        columns = ["ID", "Дата", "Ученик/Класс", "Форма", "Кол-во участников", "Тема", "Результат"]
        forms = ["тестирование", "наблюдение", "анкетирование", "беседа"]
        fields = [
            ("Дата (ГГГГ-ММ-ДД)", "date", "entry", []),
            ("Ученик или класс", "student_or_class", "entry", []),
            ("Форма проведения", "diagnostic_form", "combobox", forms),
            ("Количество участников", "participants_count", "entry", []),
            ("Тематика", "content", "text", []),
            ("Результат", "result", "entry", []),
        ]
        super().__init__(window, "Журнал диагностики", columns, db, journal_manager,
                         "diagnostics", fields, "диагностики", parent_callback)

    def _insert_record(self, record):
        self.tree.insert("", "end", iid=record['id'], values=(
            record['id'], record['record_date'], record.get('class_name', '') or record.get('student_name', ''),
            record.get('diagnostic_form', ''), record.get('participants_count', ''),
            (record.get('content', '')[:40]) + ("..." if len(record.get('content', '')) > 40 else ""),
            record.get('result', '')
        ))


class PreventionView(JournalView):
    def __init__(self, window, db, journal_manager, parent_callback):
        columns = ["ID", "Дата", "Класс", "Тема", "Кол-во присутствующих", "Результат"]
        classes = db.get_classes()
        fields = [
            ("Дата (ГГГГ-ММ-ДД)", "date", "entry", []),
            ("Класс", "class_name", "combobox", classes),
            ("Тема мероприятия", "theme", "entry", []),
            ("Количество присутствующих", "present_count", "entry", []),
            ("Результат", "result", "entry", []),
        ]
        super().__init__(window, "Журнал профилактики", columns, db, journal_manager,
                         "prevention", fields, "профилактики", parent_callback)

    def _insert_record(self, record):
        self.tree.insert("", "end", iid=record['id'], values=(
            record['id'], record['record_date'], record.get('class_name', ''),
            record.get('theme', ''), record.get('present_count', ''), record.get('result', '')
        ))


class CorrectionView(JournalView):
    def __init__(self, window, db, journal_manager, parent_callback):
        columns = ["ID", "Дата", "Ученик", "Класс", "Причина/тема", "Результат/динамика"]
        students = db.get_all_students()
        student_list = [f"{s['full_name']} ({s['class_name']})" for s in students]
        fields = [
            ("Дата (ГГГГ-ММ-ДД)", "date", "entry", []),
            ("Ученик", "student_name", "combobox", student_list),
            ("Причина обращения/тема", "reason_topic", "entry", []),
            ("Результат/динамика", "result", "entry", []),
        ]
        super().__init__(window, "Журнал коррекционной работы", columns, db, journal_manager,
                         "correction", fields, "коррекции", parent_callback)

    def _insert_record(self, record):
        class_name = record.get('class_name', '')
        if not class_name and record.get('student_id'):
            student = self.db.get_student_by_id(record.get('student_id'))
            class_name = student.get('class_name', '') if student else ''
        self.tree.insert("", "end", iid=record['id'], values=(
            record['id'], record['record_date'], record.get('student_name', ''),
            class_name, record.get('reason_topic', ''), record.get('result', '')
        ))


class MainApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Модуль ведения журналов социального педагога")
        self.root.geometry("600x600")
        self.root.configure(bg="#2c3e50")
        self.db = Database()
        self.journal_manager = JournalManager(self.db)
        self._create_widgets()

    def _create_widgets(self):
        title = tk.Label(self.root, text="Модуль ведения журналов", font=("Segoe UI", 20, "bold"),
                         bg="#2c3e50", fg="white")
        title.pack(pady=30)

        subtitle = tk.Label(self.root, text="Выберите журнал для работы", font=("Segoe UI", 11),
                            bg="#2c3e50", fg="#bdc3c7")
        subtitle.pack(pady=(0, 30))

        buttons = [
            ("📋 Журнал консультаций", self.open_consultations, "#3498db"),
            ("🔬 Журнал диагностики", self.open_diagnostics, "#2ecc71"),
            ("🛡 Журнал профилактики", self.open_prevention, "#e67e22"),
            ("🎯 Журнал коррекционной работы", self.open_correction, "#9b59b6"),
        ]

        for text, cmd, color in buttons:
            btn = tk.Button(self.root, text=text, command=cmd, font=("Segoe UI", 12),
                            bg=color, fg="white", padx=20, pady=12, relief=tk.FLAT,
                            cursor="hand2", activebackground=self._darken(color))
            btn.pack(pady=8, padx=50, fill=tk.X)

        # Кнопка общей архивации
        tk.Button(self.root, text="📁 Архивировать ВСЕ записи", command=self.archive_everything,
                  font=("Segoe UI", 12), bg="#795548", fg="white", padx=20, pady=12,
                  relief=tk.FLAT, cursor="hand2", activebackground="#5d4037").pack(pady=(30, 8), padx=50, fill=tk.X)

        # Кнопка общей разархивации
        tk.Button(self.root, text="🔄 Восстановить ВСЕ записи из архива", command=self.unarchive_everything,
                  font=("Segoe UI", 12), bg="#009688", fg="white", padx=20, pady=12,
                  relief=tk.FLAT, cursor="hand2", activebackground="#00796b").pack(pady=8, padx=50, fill=tk.X)

    def _darken(self, color):
        colors = {"#3498db": "#2980b9", "#2ecc71": "#27ae60", "#e67e22": "#d35400", "#9b59b6": "#8e44ad"}
        return colors.get(color, color)

    def archive_everything(self):
        """Архивирует ВСЕ записи из ВСЕХ журналов"""
        record_types = ["consultation", "diagnostics", "prevention", "correction"]
        total = 0
        archived = 0

        for rt in record_types:
            records = self.db.get_journal_records(record_type=rt, include_archived=False)
            total += len(records)
            for r in records:
                success, _ = self.journal_manager.archive_record(r['id'])
                if success:
                    archived += 1

        if total == 0:
            messagebox.showinfo("Информация", "Нет записей для архивации")
        else:
            messagebox.showinfo("Успех", f"Архивировано {archived} из {total} записей")

    def unarchive_everything(self):
        """Восстанавливает ВСЕ архивные записи из ВСЕХ журналов"""
        record_types = ["consultation", "diagnostics", "prevention", "correction"]
        total = 0
        unarchived = 0

        for rt in record_types:
            records = self.db.get_journal_records(record_type=rt, include_archived=True)
            archive_records = [r for r in records if r.get('is_archived', 0) == 1]
            total += len(archive_records)
            for r in archive_records:
                success, _ = self.journal_manager.unarchive_record(r['id'])
                if success:
                    unarchived += 1

        if total == 0:
            messagebox.showinfo("Информация", "Нет архивных записей для восстановления")
        else:
            messagebox.showinfo("Успех", f"Восстановлено {unarchived} из {total} архивных записей")

    def _show_main(self):
        self.root.deiconify()

    def _on_child_close(self, child_window):
        child_window.destroy()
        self._show_main()

    def open_consultations(self):
        self.root.withdraw()
        win = tk.Toplevel(self.root)
        ConsultationsView(win, self.db, self.journal_manager, self._show_main)
        win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_close(win))

    def open_diagnostics(self):
        self.root.withdraw()
        win = tk.Toplevel(self.root)
        DiagnosticsView(win, self.db, self.journal_manager, self._show_main)
        win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_close(win))

    def open_prevention(self):
        self.root.withdraw()
        win = tk.Toplevel(self.root)
        PreventionView(win, self.db, self.journal_manager, self._show_main)
        win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_close(win))

    def open_correction(self):
        self.root.withdraw()
        win = tk.Toplevel(self.root)
        CorrectionView(win, self.db, self.journal_manager, self._show_main)
        win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_close(win))

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = MainApp()
    app.run()