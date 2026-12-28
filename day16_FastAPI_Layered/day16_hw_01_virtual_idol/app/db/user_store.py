def initialize(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            user_number INTEGER PRIMARY KEY, login_id TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL, nickname TEXT NOT NULL, role TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(
            token_hash TEXT PRIMARY KEY, user_number INTEGER NOT NULL REFERENCES users,
            expires_at INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS memories(
            memory_number INTEGER PRIMARY KEY AUTOINCREMENT,
            user_number INTEGER NOT NULL REFERENCES users,
            idol_number INTEGER NOT NULL REFERENCES idols, content TEXT NOT NULL);
    """)


def find(db, login_id):
    return db.execute("SELECT * FROM users WHERE login_id=?", (login_id,)).fetchone()


def insert(db, login_id, password_hash, nickname, role):
    with db:
        return db.execute("""
            INSERT INTO users(login_id,password_hash,nickname,role) VALUES(?,?,?,?)
            ON CONFLICT(login_id) DO NOTHING
        """, (login_id, password_hash, nickname, role)).rowcount == 1


def save_session(db, digest, number):
    with db:
        db.execute("DELETE FROM sessions WHERE expires_at <= unixepoch()")
        db.execute("INSERT INTO sessions VALUES (?, ?, unixepoch()+3600)", (digest, number))


def session_user(db, digest):
    row = db.execute("""
        SELECT user_number,nickname,role FROM users JOIN sessions USING(user_number)
        WHERE token_hash=? AND expires_at > unixepoch()
    """, (digest,)).fetchone()
    return dict(row) if row else None
