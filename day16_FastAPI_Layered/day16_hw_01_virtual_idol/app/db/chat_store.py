from contextlib import closing

from app.db.connection import open_connection


def initialize():
    with closing(open_connection()) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS chats (
                chat_number INTEGER PRIMARY KEY,
                user_number INTEGER NOT NULL REFERENCES users,
                idol_number INTEGER NOT NULL REFERENCES idols,
                message TEXT NOT NULL, reply TEXT NOT NULL, photo TEXT
            );
            CREATE INDEX IF NOT EXISTS chat_history
                ON chats(user_number, idol_number, chat_number);
            CREATE TABLE IF NOT EXISTS photo_slots (
                filename TEXT PRIMARY KEY,
                user_number INTEGER NOT NULL REFERENCES users,
                day TEXT NOT NULL
            );
        """)


def history(db, user, idol, limit=-1):
    rows = db.execute("""
        SELECT message, reply, photo FROM chats
        WHERE user_number=? AND idol_number=? ORDER BY chat_number DESC LIMIT ?
    """, (user, idol, limit))
    return [dict(row) for row in rows][::-1]


def save(db, user, idol, message, reply, photo):
    with db:
        db.execute("""
            INSERT INTO chats(user_number, idol_number, message, reply, photo)
            VALUES (?, ?, ?, ?, ?)
        """, (user, idol, message, reply, photo))


def remember(db, user, idol, content):
    with db:
        db.execute("""
            INSERT INTO memories(user_number, idol_number, content)
            SELECT ?, ?, ? WHERE NOT EXISTS (
                SELECT 1 FROM memories WHERE user_number=? AND idol_number=? AND content=?
            )
        """, (user, idol, content, user, idol, content))


def upcoming(db, idol, now, live_only):
    rows = db.execute("""
        SELECT title, kind, starts_at FROM schedules
        WHERE idol_number=? AND starts_at>=? AND (?=0 OR kind='라이브 방송')
        ORDER BY starts_at
    """, (idol, now, live_only))
    return [dict(row) for row in rows]


def reserve(db, user, day, filename):
    # 생성 중인 요청도 세어 동시에 네 장이 만들어지지 않게 한다.
    with db:
        return db.execute("""
            INSERT INTO photo_slots(filename, user_number, day)
            SELECT ?, ?, ? WHERE (
                SELECT COUNT(*) FROM photo_slots WHERE user_number=? AND day=?
            ) < 3
        """, (filename, user, day, user, day)).rowcount == 1


def release(db, filename):
    with db:
        db.execute("DELETE FROM photo_slots WHERE filename=?", (filename,))
