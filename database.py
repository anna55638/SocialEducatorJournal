import sqlite3
import os
from datetime import datetime


class Database:
    def __init__(self, db_path="data/journal.db"):
        self.db_path = db_path
        # Создаём папку только если это не тестовая БД
        if not db_path.endswith('test.db'):
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._create_tables()
        # Добавляем тестовые данные только если это не тестовая БД
        if not db_path.endswith('test.db'):
            self._add_test_data()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _create_tables(self):
        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                class_name TEXT NOT NULL,
                birth_date TEXT,
                parent_name TEXT,
                status TEXT DEFAULT 'active'
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Journal (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                record_type TEXT NOT NULL,
                record_date TEXT NOT NULL,
                student_id INTEGER,
                class_name TEXT,
                result TEXT NOT NULL,
                content TEXT,
                parent_name TEXT,
                recommendations TEXT,
                diagnostic_form TEXT,
                participants_count INTEGER,
                theme TEXT,
                present_count INTEGER,
                reason_topic TEXT,
                dynamics TEXT,
                is_archived INTEGER DEFAULT 0,
                FOREIGN KEY (student_id) REFERENCES Students(id)
            )
        ''')

        cursor.execute('CREATE INDEX IF NOT EXISTS idx_journal_date ON Journal(record_date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_journal_type ON Journal(record_type)')
        conn.commit()
        conn.close()

    def _add_test_data(self):
        """Добавляет тестовые данные для демонстрации"""
        conn = self._get_connection()
        cursor = conn.cursor()

        # Проверяем, есть ли уже ученики
        cursor.execute("SELECT COUNT(*) FROM Students")
        if cursor.fetchone()[0] == 0:
            # Добавляем учеников (5А, 5Б, 6А, 6Б, 7А, 7Б, 8А, 9А, 10А, 11А)
            students = [
                # 5 классы
                ("Алексеев Дмитрий Сергеевич", "5А", "2013-04-12", "Алексеева Н.В."),
                ("Борисова Анна Игоревна", "5А", "2013-07-23", "Борисова Е.М."),
                ("Васильев Максим Андреевич", "5А", "2013-01-05", "Васильева О.П."),
                ("Григорьева Екатерина Дмитриевна", "5А", "2013-09-17", "Григорьева Т.С."),
                ("Дмитриев Артём Владимирович", "5А", "2013-02-28", "Дмитриева Л.А."),
                ("Егорова Юлия Павловна", "5Б", "2013-05-14", "Егорова И.В."),
                ("Жуков Кирилл Алексеевич", "5Б", "2013-08-09", "Жукова М.Н."),
                ("Зайцева Полина Андреевна", "5Б", "2013-11-30", "Зайцева С.В."),
                ("Иванов Сергей Петрович", "5Б", "2013-03-19", "Иванова Е.И."),
                ("Козлова Виктория Сергеевна", "5Б", "2013-06-25", "Козлова Н.Г."),
                # 6 классы
                ("Кузнецов Никита Ильич", "6А", "2012-01-10", "Кузнецова А.С."),
                ("Лобанова Алина Михайловна", "6А", "2012-04-03", "Лобанова О.В."),
                ("Морозов Данила Олегович", "6А", "2012-07-18", "Морозова Е.А."),
                ("Новикова София Дмитриевна", "6А", "2012-10-22", "Новикова Т.Н."),
                ("Орлов Тимофей Андреевич", "6Б", "2012-02-14", "Орлова И.П."),
                ("Павлова Василиса Григорьевна", "6Б", "2012-05-27", "Павлова М.В."),
                ("Романов Егор Артёмович", "6Б", "2012-08-30", "Романова С.В."),
                ("Соловьева Полина Ивановна", "6Б", "2012-12-04", "Соловьева Л.С."),
                # 7 классы
                ("Тимофеев Александр Романович", "7А", "2011-03-15", "Тимофеева Е.Г."),
                ("Ульянова Анастасия Петровна", "7А", "2011-06-08", "Ульянова Н.И."),
                ("Фролов Илья Владимирович", "7А", "2011-09-21", "Фролова Т.А."),
                ("Харитонова Вероника Алексеевна", "7Б", "2011-01-17", "Харитонова С.Б."),
                ("Цветков Даниил Сергеевич", "7Б", "2011-04-09", "Цветкова Л.М."),
                ("Чернова Мария Андреевна", "7Б", "2011-07-12", "Чернова О.В."),
                # 8 классы
                ("Шевченко Арсений Богданович", "8А", "2010-10-05", "Шевченко Т.Д."),
                ("Щербакова Ксения Егоровна", "8А", "2010-02-18", "Щербакова И.С."),
                ("Юрьев Михаил Андреевич", "8Б", "2010-05-01", "Юрьева Н.В."),
                ("Яковлева Дарья Павловна", "8Б", "2010-08-24", "Яковлева Е.С."),
                # 9 классы
                ("Андреев Павел Сергеевич", "9А", "2009-11-11", "Андреева М.Н."),
                ("Белова Татьяна Игоревна", "9А", "2009-03-29", "Белова О.В."),
                ("Волков Денис Алексеевич", "9Б", "2009-06-06", "Волкова Е.А."),
                ("Гаврилова Ирина Дмитриевна", "9Б", "2009-09-09", "Гаврилова Т.С."),
                # 10-11 классы
                ("Данилов Евгений Викторович", "10А", "2008-12-31", "Данилова С.В."),
                ("Емельянова Анна Сергеевна", "10А", "2008-04-15", "Емельянова Л.А."),
                ("Жилин Глеб Алексеевич", "11А", "2007-08-20", "Жилина М.И."),
                ("Зорина Елизавета Павловна", "11А", "2007-02-10", "Зорина Н.С."),
            ]
            for s in students:
                cursor.execute('''
                    INSERT INTO Students (full_name, class_name, birth_date, parent_name, status)
                    VALUES (?, ?, ?, ?, 'active')
                ''', s)

            # Получаем ID учеников для привязки записей
            cursor.execute("SELECT id, full_name, class_name FROM Students")
            student_rows = cursor.fetchall()
            student_map = {row['full_name']: {'id': row['id'], 'class': row['class_name']} for row in student_rows}

            # Функция для получения ID по имени
            def get_id(name):
                return student_map.get(name, {}).get('id')

            # Добавляем записи консультаций (за 2025-2026 учебный год)
            consultations = [
                (student_map["Алексеев Дмитрий Сергеевич"]["id"], "2025-09-15", "Сложности с математикой", "Рекомендованы дополнительные занятия", "Алексеева Н.В."),
                (student_map["Борисова Анна Игоревна"]["id"], "2025-10-02", "Конфликт с одноклассницей", "Конфликт разрешён", "Борисова Е.М."),
                (student_map["Васильев Максим Андреевич"]["id"], "2025-10-20", "Низкая успеваемость по русскому языку", "Назначены консультации с учителем", "Васильева О.П."),
                (student_map["Григорьева Екатерина Дмитриевна"]["id"], "2025-11-05", "Проблемы с адаптацией в новом классе", "Рекомендации по социализации", "Григорьева Т.С."),
                (student_map["Кузнецов Никита Ильич"]["id"], "2025-11-18", "Поведение на уроках", "Проведена беседа", "Кузнецова А.С."),
                (student_map["Лобанова Алина Михайловна"]["id"], "2025-12-01", "Трудности с домашними заданиями", "Организован контроль", "Лобанова О.В."),
                (student_map["Тимофеев Александр Романович"]["id"], "2025-12-12", "Пропуски занятий без причины", "Поставлен на учёт", "Тимофеева Е.Г."),
                (student_map["Ульянова Анастасия Петровна"]["id"], "2026-01-20", "Конфликт с родителями", "Психологическая консультация", "Ульянова Н.И."),
                (student_map["Шевченко Арсений Богданович"]["id"], "2026-02-05", "Выбор профессии", "Профориентационная беседа", "Шевченко Т.Д."),
                (student_map["Андреев Павел Сергеевич"]["id"], "2026-02-18", "Подготовка к ОГЭ", "Составлен план подготовки", "Андреева М.Н."),
                (student_map["Данилов Евгений Викторович"]["id"], "2026-03-01", "Тревожность перед ЕГЭ", "Рекомендации психолога", "Данилова С.В."),
                (student_map["Жилин Глеб Алексеевич"]["id"], "2026-03-15", "Конфликт с учителем", "Проведена беседа с обеими сторонами", "Жилина М.И."),
                (student_map["Егорова Юлия Павловна"]["id"], "2025-09-10", "Проблемы с чтением", "Рекомендации логопеда", "Егорова И.В."),
                (student_map["Жуков Кирилл Алексеевич"]["id"], "2025-09-25", "Нарушение дисциплины", "Проведена профилактическая беседа", "Жукова М.Н."),
                (student_map["Зайцева Полина Андреевна"]["id"], "2025-10-10", "Стресс после контрольной", "Консультация психолога", "Зайцева С.В."),
            ]

            for student_id, date, topic, result, parent in consultations:
                cursor.execute('''
                    INSERT INTO Journal (
                        record_type, record_date, student_id, result, content, parent_name, class_name
                    ) VALUES ('consultation', ?, ?, ?, ?, ?, ?)
                ''', (date, student_id, result, topic, parent, student_map.get(student_id, {}).get('class', '')))

            # Добавляем записи диагностики
            diagnostics = [
                ("5А", "2025-09-20", "Уровень тревожности", "25", "Выявлен повышенный уровень тревожности у 30% класса"),
                ("5Б", "2025-10-05", "Адаптация к средней школе", "26", "Большинство учащихся адаптировались успешно"),
                ("6А", "2025-10-25", "Уровень мотивации к учёбе", "22", "Средний уровень мотивации"),
                ("6Б", "2025-11-15", "Конфликтные ситуации в классе", "24", "Выявлены зоны конфликта"),
                ("7А", "2025-12-01", "Профориентация", "28", "Интересы разнообразны"),
                ("7Б", "2026-01-10", "Уровень агрессивности", "27", "Показатели в норме"),
                ("8А", "2026-01-25", "Эмоциональное состояние", "24", "Требуется работа с тревожностью"),
                ("8Б", "2026-02-10", "Склонность к риску", "26", "Выявлены учащиеся группы риска"),
                ("9А", "2026-02-20", "Профессиональное самоопределение", "28", "Большинство определились с выбором"),
                ("9Б", "2026-03-05", "Уровень стресса перед экзаменами", "27", "Повышенный уровень у 40%"),
            ]

            for class_name, date, topic, count, result in diagnostics:
                cursor.execute('''
                    INSERT INTO Journal (
                        record_type, record_date, class_name, result, content, diagnostic_form, participants_count
                    ) VALUES ('diagnostics', ?, ?, ?, ?, 'анкетирование', ?)
                ''', (date, class_name, result, topic, int(count)))

            # Добавляем записи профилактики
            preventions = [
                ("5А", "2025-09-10", "Правила дорожного движения", "28", "Проведена беседа"),
                ("5Б", "2025-09-18", "Здоровый образ жизни", "26", "Лекция о вреде курения"),
                ("6А", "2025-10-10", "Буллинг в школе", "22", "Тренинг по профилактике буллинга"),
                ("6Б", "2025-10-15", "Ответственность несовершеннолетних", "24", "Встреча с инспектором ПДН"),
                ("7А", "2025-11-05", "Профилактика суицидального поведения", "28", "Беседа с психологом"),
                ("7Б", "2025-11-20", "Экстремизм и терроризм", "27", "Просмотр видеофильма"),
                ("8А", "2025-12-05", "ВИЧ/СПИД", "24", "Лекция с приглашённым врачом"),
                ("8Б", "2025-12-15", "Профилактика наркомании", "26", "Антинаркотическая акция"),
                ("9А", "2026-01-15", "Противопожарная безопасность", "28", "Инструктаж"),
                ("9Б", "2026-01-25", "Профилактика правонарушений", "27", "Беседа с инспектором"),
                ("10А", "2026-02-01", "Профилактика COVID-19", "24", "Санитарно-просветительская работа"),
                ("11А", "2026-02-15", "Стресс перед экзаменами", "22", "Тренинг по снятию стресса"),
            ]

            for class_name, date, theme, count, result in preventions:
                cursor.execute('''
                    INSERT INTO Journal (
                        record_type, record_date, class_name, result, theme, present_count
                    ) VALUES ('prevention', ?, ?, ?, ?, ?)
                ''', (date, class_name, result, theme, int(count)))

            # Добавляем записи коррекционной работы
            corrections = [
                ("Иванов Сергей Петрович", "2025-10-01", "Агрессивное поведение", "Снижение уровня агрессии", "5Б"),
                ("Соловьева Полина Ивановна", "2025-10-08", "Социальная изоляция", "Улучшение коммуникации", "6Б"),
                ("Чернова Мария Андреевна", "2025-10-25", "Заниженная самооценка", "Повышение самооценки", "7Б"),
                ("Щербакова Ксения Егоровна", "2025-11-10", "Тревожность", "Уменьшение тревожности", "8А"),
                ("Яковлева Дарья Павловна", "2025-11-20", "Конфликты с одноклассниками", "Конфликт разрешён", "8Б"),
                ("Белова Татьяна Игоревна", "2025-12-05", "Низкая успеваемость", "Повышение успеваемости", "9А"),
                ("Волков Денис Алексеевич", "2025-12-15", "Нарушение дисциплины", "Нормализация поведения", "9Б"),
                ("Емельянова Анна Сергеевна", "2026-01-15", "Эмоциональная нестабильность", "Стабилизация состояния", "10А"),
                ("Козлова Виктория Сергеевна", "2026-01-25", "Трудности с адаптацией", "Адаптировалась", "5Б"),
                ("Морозов Данила Олегович", "2026-02-05", "Повышенная тревожность", "Положительная динамика", "6А"),
            ]

            for full_name, date, reason, result, class_name in corrections:
                student_id = get_id(full_name)
                if student_id:
                    cursor.execute('''
                        INSERT INTO Journal (
                            record_type, record_date, student_id, result, reason_topic, class_name
                        ) VALUES ('correction', ?, ?, ?, ?, ?)
                    ''', (date, student_id, result, reason, class_name))

            conn.commit()
        conn.close()

    # === Ученики ===
    def get_all_students(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, full_name, class_name FROM Students WHERE status = "active" ORDER BY full_name')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_classes(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT DISTINCT class_name FROM Students WHERE status = "active" ORDER BY class_name')
        rows = cursor.fetchall()
        conn.close()
        return [row['class_name'] for row in rows]

    def get_students_count_in_class(self, class_name):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as count FROM Students WHERE class_name = ? AND status = "active"', (class_name,))
        row = cursor.fetchone()
        conn.close()
        return row['count'] if row else 0

    # === Записи ===
    def add_journal_record(self, **kwargs):
        conn = self._get_connection()
        cursor = conn.cursor()
        columns = ', '.join(kwargs.keys())
        placeholders = ', '.join(['?' for _ in kwargs])
        cursor.execute(f'INSERT INTO Journal ({columns}) VALUES ({placeholders})', tuple(kwargs.values()))
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return record_id

    def update_journal_record(self, record_id, **kwargs):
        conn = self._get_connection()
        cursor = conn.cursor()
        set_clause = ', '.join([f"{k} = ?" for k in kwargs.keys()])
        cursor.execute(f'UPDATE Journal SET {set_clause} WHERE id = ?', tuple(list(kwargs.values()) + [record_id]))
        conn.commit()
        conn.close()

    def delete_record(self, record_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM Journal WHERE id = ?', (record_id,))
        conn.commit()
        conn.close()

    def archive_record(self, record_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE Journal SET is_archived = 1 WHERE id = ?', (record_id,))
        conn.commit()
        conn.close()

    def get_journal_records(self, record_type=None, start_date=None, end_date=None, class_name=None, include_archived=False):
        conn = self._get_connection()
        cursor = conn.cursor()
        query = '''
            SELECT j.*, s.full_name as student_name 
            FROM Journal j
            LEFT JOIN Students s ON j.student_id = s.id
            WHERE 1=1
        '''
        params = []
        if not include_archived:
            query += ' AND j.is_archived = 0'
        if record_type:
            query += ' AND j.record_type = ?'
            params.append(record_type)
        if start_date:
            query += ' AND j.record_date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND j.record_date <= ?'
            params.append(end_date)
        if class_name:
            query += ' AND (j.class_name = ? OR s.class_name = ?)'
            params.extend([class_name, class_name])
        query += ' ORDER BY j.record_date DESC'
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_record_by_id(self, record_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT j.*, s.full_name as student_name 
            FROM Journal j
            LEFT JOIN Students s ON j.student_id = s.id
            WHERE j.id = ?
        ''', (record_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def get_student_by_id(self, student_id):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, full_name, class_name FROM Students WHERE id = ?', (student_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None
    
    def unarchive_record(self, record_id):
        """Восстанавливает запись из архива (снимает маркер is_archived)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE Journal SET is_archived = 0 WHERE id = ?', (record_id,))
        conn.commit()
        conn.close()

    def get_journal_records_by_class(self, record_type, class_name):
        """Получение записей по классу (для тестирования)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        query = '''
            SELECT j.*, s.full_name as student_name 
            FROM Journal j
            LEFT JOIN Students s ON j.student_id = s.id
            WHERE j.record_type = ? AND j.class_name = ? AND j.is_archived = 0
            ORDER BY j.record_date DESC
        '''
        cursor.execute(query, (record_type, class_name))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]