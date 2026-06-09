from validation_service import ValidationService


class JournalManager:
    def __init__(self, db):
        self.db = db
        self.validator = ValidationService()

    def create_record(self, record_type, data):
        is_valid, msg = self._validate(record_type, data)
        if not is_valid:
            return False, msg
        data['record_type'] = record_type
        record_id = self.db.add_journal_record(**data)
        return True, "Запись успешно создана"

    def edit_record(self, record_id, record_type, data):
        is_valid, msg = self._validate(record_type, data)
        if not is_valid:
            return False, msg
        data['record_type'] = record_type
        self.db.update_journal_record(record_id, **data)
        return True, "Запись успешно обновлена"

    def delete_record(self, record_id):
        self.db.delete_record(record_id)
        return True, "Запись удалена"

    def archive_record(self, record_id):
        self.db.archive_record(record_id)
        return True, "Запись заархивирована"

    def _validate(self, record_type, data):
        # Дата
        is_valid, msg = self.validator.validate_date(data.get('record_date', ''))
        if not is_valid:
            return False, msg

        if record_type == "consultation":
            is_valid, msg = self.validator.validate_required_fields(
                [data.get('record_date'), data.get('student_id'), data.get('parent_name'), data.get('result')],
                ["дата", "ученик", "ФИО родителя", "результат"]
            )
            if not is_valid:
                return False, msg

        elif record_type == "diagnostics":
            is_valid, msg = self.validator.validate_required_fields(
                [data.get('record_date'), data.get('diagnostic_form'), data.get('participants_count'), data.get('result')],
                ["дата", "форма проведения", "количество участников", "результат"]
            )
            if not is_valid:
                return False, msg
            is_valid, msg = self.validator.validate_participants_count(data.get('participants_count', 0))
            if not is_valid:
                return False, msg

        elif record_type == "prevention":
            is_valid, msg = self.validator.validate_required_fields(
                [data.get('record_date'), data.get('class_name'), data.get('theme'), data.get('present_count'), data.get('result')],
                ["дата", "класс", "тема", "количество присутствующих", "результат"]
            )
            if not is_valid:
                return False, msg
            max_count = self.db.get_students_count_in_class(data.get('class_name', ''))
            is_valid, msg = self.validator.validate_present_count(data.get('present_count', 0), max_count)
            if not is_valid:
                return False, msg

        elif record_type == "correction":
            is_valid, msg = self.validator.validate_required_fields(
                [data.get('record_date'), data.get('student_id'), data.get('reason_topic'), data.get('result')],
                ["дата", "ученик", "причина/тема", "результат"]
            )
            if not is_valid:
                return False, msg

        return True, ""
    
    def unarchive_record(self, record_id):
        """Восстанавливает запись из архива"""
        self.db.unarchive_record(record_id)
        return True, "Запись восстановлена из архива"