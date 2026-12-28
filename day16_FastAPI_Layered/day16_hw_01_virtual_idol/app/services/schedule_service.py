from sqlite3 import Connection

from app.db import idol_store, schedule_store


def list_schedules(db: Connection, idol_number: int | None, month: str | None):
    return schedule_store.list_schedules(db, idol_number, month)


class UnknownIdol(Exception):
    pass


class DuplicateSchedule(Exception):
    pass


def register(db, data):
    if not idol_store.find_idol(db, data["idol_number"]):
        raise UnknownIdol
    result = schedule_store.insert(db, data)
    if not result:
        raise DuplicateSchedule
    return result
