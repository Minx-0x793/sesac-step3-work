from sqlite3 import Connection

from app.db import idol_store


def with_photo(idol: dict, photo_base: str):
    idol["image_url"] = photo_base + idol.pop("image")
    return idol


def list_idols(db: Connection, photo_base: str):
    return [with_photo(idol, photo_base) for idol in idol_store.list_idols(db)]


def get_idol(db: Connection, idol_number: int, photo_base: str):
    idol = idol_store.find_idol(db, idol_number)
    if idol is None:
        return None
    return with_photo(idol, photo_base)
