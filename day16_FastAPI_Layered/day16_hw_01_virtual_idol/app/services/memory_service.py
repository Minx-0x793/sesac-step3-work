from app.db import memory_store


def list_mine(db, user, idol_number):
    return memory_store.list_memories(db, user["user_number"], idol_number)


def delete_mine(db, user, memory_number):
    return memory_store.delete_memory(db, user["user_number"], memory_number)
