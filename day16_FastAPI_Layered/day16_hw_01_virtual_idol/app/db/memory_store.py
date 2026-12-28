def list_memories(db, number, idol):
    rows = db.execute("""
        SELECT memory_number, idol_number, content FROM memories
        WHERE user_number=? AND (? IS NULL OR idol_number=?) ORDER BY memory_number
    """, (number, idol, idol))
    return [dict(row) for row in rows]


def delete_memory(db, number, memory):
    with db:
        return db.execute("DELETE FROM memories WHERE user_number=? AND memory_number=?",
                          (number, memory)).rowcount == 1
