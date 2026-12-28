from sqlite3 import Connection

from app.db import schedule_store


def list_schedules(db: Connection, idol_number: int | None, month: str | None):
    return schedule_store.list_schedules(db, idol_number, month)
