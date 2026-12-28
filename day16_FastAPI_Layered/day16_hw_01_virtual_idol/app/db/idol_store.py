import json
from sqlite3 import Connection


def list_idols(db: Connection):
    rows = db.execute("SELECT idol_number, name, image FROM idols ORDER BY idol_number")
    return [dict(row) for row in rows]


def find_idol(db: Connection, idol_number: int):
    row = db.execute("SELECT * FROM idols WHERE idol_number = ?", (idol_number,)).fetchone()
    if row is None:
        return None
    return {**row, "likes": json.loads(row["likes"])}
