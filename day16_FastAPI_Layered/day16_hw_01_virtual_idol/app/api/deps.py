from contextlib import closing
from sqlite3 import Connection
from typing import Annotated

from fastapi import Depends

from app.db.connection import open_connection


def get_db():
    with closing(open_connection()) as db:
        yield db


Database = Annotated[Connection, Depends(get_db)]
