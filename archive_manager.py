class ArchiveManager:
    """Управление архивированием записей"""

    def __init__(self, db, journal_manager):
        self.db = db
        self.journal_manager = journal_manager

    def get_records_for_archive(self, record_type=None, start_date=None, end_date=None, class_name=None):
        """Получение записей для архивации с фильтрацией"""
        return self.db.get_journal_records(
            record_type=record_type,
            start_date=start_date,
            end_date=end_date,
            class_name=class_name,
            include_archived=False
        )

    def archive_selected_records(self, record_ids):
        """Архивирование выбранных записей"""
        success_count = 0
        for record_id in record_ids:
            self.db.archive_record(record_id)
            success_count += 1
        return success_count