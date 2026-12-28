from sqlite3 import Connection


def list_schedules(db: Connection, idol_number: int | None, month: str | None):
    rows = db.execute("""
        SELECT schedule_number, idol_number, title, kind, starts_at
        FROM schedules
        WHERE (:idol IS NULL OR idol_number = :idol)
          AND (:month IS NULL OR substr(starts_at, 1, 7) = :month)
        ORDER BY starts_at, schedule_number
    """, {"idol": idol_number, "month": month})
    return [dict(row) for row in rows]


def insert(db, data):
    with db:
        row = db.execute("""
            INSERT INTO schedules (idol_number, title, kind, starts_at)
            VALUES (:idol_number, :title, :kind, :starts_at)
            ON CONFLICT(idol_number, starts_at) DO NOTHING
            RETURNING *
        """, data).fetchone()
        return dict(row) if row else None
