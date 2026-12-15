from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import db

PRIORITIES: Tuple[str, ...] = ('Низкий', 'Средний', 'Высокий')
STATUSES: Tuple[str, ...] = ('Новая', 'В процессе', 'Выполнена')

def validate_task_data(title: str, priority: str, deadline: str, status: str) -> None:
    if not title.strip():
        raise ValueError('Название задачи не может быть пустым.')
    if priority not in PRIORITIES:
        raise ValueError(f'Недопустимый приоритет: {priority}')
    if status not in STATUSES:
        raise ValueError(f'Недопустимый статус: {status}')

    try:
        datetime.strptime(deadline, '%Y-%m-%d')
    except ValueError:
        raise ValueError('Неверный формат даты. Используйте ГГГГ-ММ-ДД (например, 2026-12-31).')

def add_task(title: str, description: str, priority: str, deadline: str, status: str = 'Новая') -> Optional[int]:
    validate_task_data(title, priority, deadline, status)

    query = '''
    INSERT INTO tasks (title, description, priority, deadline, status)
    VALUES (?, ?, ?, ?, ?)
    '''
    params = (title.strip(), description.strip(), priority, deadline, status)

    return db.execute(query, params)

def get_all_tasks() -> List[Dict[str, Any]]:
    query = 'SELECT * FROM tasks ORDER BY id ASC'
    return db.fetchall(query)

def get_task_by_id(task_id: int) -> Optional[Dict[str, Any]]:
    query = 'SELECT * FROM tasks WHERE id = ?'
    return db.fetchone(query, (task_id,))

def update_task(task_id: int, title: str, description: str, priority: str, deadline: str, status: str) -> bool:
    validate_task_data(title, priority, deadline, status)

    query = '''
    UPDATE tasks
    SET title = ?, description = ?, priority = ?, deadline = ?, status = ?
    WHERE id = ?
    '''
    params = (title.strip(), description.strip(), priority, deadline, status, task_id)
    updated = db.execute_rowcount(query, params)

    return updated is not None and updated > 0

def delete_task(task_id: int) -> bool:
    query = 'DELETE FROM tasks WHERE id = ?'
    deleted = db.execute_rowcount(query, (task_id,))

    return deleted is not None and deleted > 0