from datetime import datetime


class ValidationService:
    @staticmethod
    def validate_date(date_str):
        if not date_str or date_str.strip() == "":
            return False, "Дата не может быть пустой"
        try:
            input_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            if input_date > datetime.now().date():
                return False, "Дата не может быть позже текущей"
            return True, ""
        except ValueError:
            return False, "Неверный формат даты (ГГГГ-ММ-ДД)"

    @staticmethod
    def validate_required_fields(fields, names):
        missing = [names[i] for i, f in enumerate(fields) if not f or str(f).strip() == ""]
        if missing:
            return False, f"Заполните поля: {', '.join(missing)}"
        return True, ""

    @staticmethod
    def validate_participants_count(count):
        try:
            c = int(count)
            if c < 1:
                return False, "Количество участников должно быть больше 0"
            if c > 500:
                return False, "Количество участников не может превышать 500"
            return True, ""
        except ValueError:
            return False, "Введите целое число"

    @staticmethod
    def validate_present_count(count, max_count):
        try:
            c = int(count)
            if c < 0:
                return False, "Количество присутствующих не может быть отрицательным"
            if c > max_count:
                return False, f"Количество присутствующих не может превышать {max_count}"
            return True, ""
        except ValueError:
            return False, "Введите целое число"