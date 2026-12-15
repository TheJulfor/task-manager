import sqlite3
from typing import Any, Dict, List, Optional, Tuple

DB_NAME: str = 'data.db'

def init_db(db_name: str = DB_NAME) -> None:
    query = '''
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT DEFAULT '',
        priority TEXT NOT NULL,
        deadline TEXT NOT NULL,
        status TEXT NOT NULL
    )
    '''
    execute(query, db_name=db_name)

def execute(query: str, params: Tuple[Any, ...] = (), db_name: str = DB_NAME) -> Optional[int]:
    connection: Optional[sqlite3.Connection] = None
    try:
        connection = sqlite3.connect(db_name)
        cursor = connection.cursor()
        cursor.execute(query, params)
        connection.commit()
        last_id = cursor.lastrowid
        cursor.close()
        return last_id
    except sqlite3.Error as e:
        print(f'SQLite error (execute): {e}\nQuery: {query}\nParams: {params}')
        return None
    finally:
        if connection:
            connection.close()

def execute_rowcount(query: str, params: Tuple[Any, ...] = (), db_name: str = DB_NAME) -> Optional[int]:
    connection: Optional[sqlite3.Connection] = None
    try:
        connection = sqlite3.connect(db_name)
        cursor = connection.cursor()
        cursor.execute(query, params)
        connection.commit()
        rowcount = cursor.rowcount
        cursor.close()
        return rowcount
    except sqlite3.Error as e:
        print(f'SQLite error (execute_rowcount): {e}\nQuery: {query}\nParams: {params}')
        return None
    finally:
        if connection:
            connection.close()

def fetchone(query: str,params: Tuple[Any, ...] = (),db_name: str = DB_NAME) -> Optional[Dict[str, Any]]:
    connection: Optional[sqlite3.Connection] = None
    result: Optional[Dict[str, Any]] = None
    try:
        connection = sqlite3.connect(db_name)
        cursor = connection.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        if row is not None:
            columns = [col[0] for col in cursor.description]
            result = dict(zip(columns, row))
        cursor.close()
    except sqlite3.Error as e:
        print(f'SQLite error (fetchone): {e}\nQuery: {query}\nParams: {params}')
    finally:
        if connection:
            connection.close()
    return result

def fetchall(query: str,params: Tuple[Any, ...] = (),db_name: str = DB_NAME) -> List[Dict[str, Any]]:
    connection: Optional[sqlite3.Connection] = None
    result: List[Dict[str, Any]] = []
    try:
        connection = sqlite3.connect(db_name)
        cursor = connection.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        result = [dict(zip(columns, row)) for row in rows]
        cursor.close()
    except sqlite3.Error as e:
        print(f'SQLite error (fetchall): {e}\nQuery: {query}\nParams: {params}')
    finally:
        if connection:
            connection.close()
    return result