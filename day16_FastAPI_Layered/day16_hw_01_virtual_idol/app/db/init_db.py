import json
from contextlib import closing

from app.core.config import DATA_DIR
from app.db.connection import open_connection


def initialize_db():
    with closing(open_connection()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("""
            CREATE TABLE IF NOT EXISTS idols (
                idol_number INTEGER PRIMARY KEY,
                name TEXT NOT NULL, image TEXT NOT NULL, age INTEGER NOT NULL,
                personality TEXT NOT NULL, speaking_style TEXT NOT NULL,
                world TEXT NOT NULL, look TEXT NOT NULL,
                likes TEXT NOT NULL, catchphrase TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                schedule_number INTEGER PRIMARY KEY,
                idol_number INTEGER NOT NULL REFERENCES idols(idol_number),
                title TEXT NOT NULL, kind TEXT NOT NULL, starts_at TEXT NOT NULL,
                UNIQUE (idol_number, starts_at)
            )
        """)
        if db.execute("SELECT 1 FROM idols LIMIT 1").fetchone():
            return

        idols = json.loads((DATA_DIR / "idols.json").read_text(encoding="utf-8"))
        for idol in idols:
            idol["likes"] = json.dumps(idol["likes"], ensure_ascii=False)
        db.executemany("""
            INSERT INTO idols (idol_number, name, image, age, personality,
                speaking_style, world, look, likes, catchphrase)
            VALUES (:idol_number, :name, :image, :age, :personality,
                :speaking_style, :world, :look, :likes, :catchphrase)
        """, idols)
        schedules = json.loads((DATA_DIR / "schedules.json").read_text(encoding="utf-8"))
        db.executemany("""
            INSERT INTO schedules (schedule_number, idol_number, title, kind, starts_at)
            VALUES (:schedule_number, :idol_number, :title, :kind, :starts_at)
        """, schedules)
