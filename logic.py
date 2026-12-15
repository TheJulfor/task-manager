from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import db

PRIORITIES: Tuple[str, ...] = ('Низкий', 'Средний', 'Высокий')
STATUSES: Tuple[str, ...] = ('Новая', 'В процессе', 'Выполнена')

def parse_date(date_str: str) -> datetime:
    """Преобразует строку формата ДД.ММ.ГГГГ в обьект datetime.

    :param date_str: Строка с датой.
    :type date_str: str
    :raises ValueError: Если дата некорректна.
    :return: Обьект datetime.
    :rtype: datetime
    """
    try:
        return datetime.strptime(date_str, '%d.%m.%Y')
    except ValueError:
        raise ValueError('Неверный формат даты. Используйте ДД.ММ.ГГГГ (например, 31.12.2026).')

def validate_task_data(title: str, priority: str, deadline: str, status: str) -> str:
    """Проверяет корректность данных задачи и возвращает нормализованную дату.

    :param title: Название задачи.
    :type title: str
    :param priority: Приоритет задачи.
    :type priority: str
    :param deadline: Срок выполнения в формате ДД.ММ.ГГГГ
    :type deadline: str
    :param status: Статус задачи.
    :type status: str
    :raises ValueError: Если название пустое, дата некорректна или указаны недопустимые приоритет/статус.
    :return: Нормализованная дата в формате ДД.ММ.ГГГГ.
    :rtype: str
    """

    if not title.strip():
        raise ValueError('Название задачи не может быть пустым.')
    if priority not in PRIORITIES:
        raise ValueError(f'Недопустимый приоритет: {priority}')
    if status not in STATUSES:
        raise ValueError(f'Недопустимый статус: {status}')

    return parse_date(deadline).strftime('%d.%m.%Y')

def add_task(title: str, description: str, priority: str, deadline: str, status: str = 'Новая') -> Optional[int]:
    """Добавляет новую задачу в базу данных.

    :param title: Название задачи.
    :type title: str
    :param description: Описание задачи.
    :type description: str
    :param priority: Приоритет задачи.
    :type priority: str
    :param deadline: Срок выполнения в формате ДД.ММ.ГГГГ
    :type deadline: str
    :param status: Статус задачи (по умолчанию 'Новая').
    :type status: str
    :return: ID созданной задачи или None при ошибке БД.
    :rtype: Optional[int]
    """

    deadline = validate_task_data(title, priority, deadline, status)

    query = '''
    INSERT INTO tasks (title, description, priority, deadline, status)
    VALUES (?, ?, ?, ?, ?)
    '''
    params = (title.strip(), description.strip(), priority, deadline, status)

    return db.execute(query, params)

def get_all_tasks() -> List[Dict[str, Any]]:
    """Возвращает список всех задач, отсортированных по ID.

    :return: Список словарей с задачами.
    :rtype: List[Dict[str, Any]]
    """

    query = 'SELECT * FROM tasks ORDER BY id ASC'
    return db.fetchall(query)

def get_task_by_id(task_id: int) -> Optional[Dict[str, Any]]:
    """Возвращает задачу по её уникальному идентификатору.

    :param task_id: ID задачи.
    :type task_id: int
    :return: Словарь с данными задачи или None, если задача не найдена.
    :rtype: Optional[Dict[str, Any]]
    """

    query = 'SELECT * FROM tasks WHERE id = ?'
    return db.fetchone(query, (task_id,))

def update_task(task_id: int, title: str, description: str, priority: str, deadline: str, status: str) -> bool:
    """Обновляет данные существующей задачи.

    :param task_id: ID редактируемой задачи.
    :type task_id: int
    :param title: Новое название задачи.
    :type title: str
    :param description: Новое описание задачи.
    :type description: str
    :param priority: Новый приоритет задачи.
    :type priority: str
    :param deadline: Новый срок выполнения в формате ДД.ММ.ГГГГ
    :type deadline: str
    :param status: Новый статус задачи.
    :type status: str
    :return: True, если задача успешно обновлена, иначе False.
    :rtype: bool
    """

    deadline = validate_task_data(title, priority, deadline, status)

    query = '''
    UPDATE tasks
    SET title = ?, description = ?, priority = ?, deadline = ?, status = ?
    WHERE id = ?
    '''
    params = (title.strip(), description.strip(), priority, deadline, status, task_id)
    updated = db.execute_rowcount(query, params)

    return updated is not None and updated > 0

def delete_task(task_id: int) -> bool:
    """Удаляет задачу из базы данных по её ID.

    :param task_id: ID удаляемой задачи.
    :type task_id: int
    :return: True, если задача удалена, иначе False.
    :rtype: bool
    """

    query = 'DELETE FROM tasks WHERE id = ?'
    deleted = db.execute_rowcount(query, (task_id,))

    return deleted is not None and deleted > 0

PRIORITY_ORDER: Dict[str, int] = {'Низкий': 1, 'Средний': 2, 'Высокий': 3}
STATUS_ORDER: Dict[str, int] = {'Новая': 1, 'В процессе': 2, 'Выполнена': 3}

def get_filtered_tasks(date_from: Optional[str] = None, date_to: Optional[str] = None, status: Optional[str] = None, priority: Optional[str] = None, sort_by: str = 'id', reverse: bool = False) -> List[Dict[str, Any]]:
    """Возвращает отфильтрованный и отсортированный список задач.

    :param date_from: Начальная дата диапазона сроков (ДД.ММ.ГГГГ).
    :type date_from: Optional[str]
    :param date_to: Конечная дата диапазона сроков (ДД.ММ.ГГГГ).
    :type date_to: Optional[str]
    :param status: Фильтр по статусу ('Все' или конкретный статус).
    :type status: Optional[str]
    :param priority: Фильтр по приоритету ('Все' или конкретный приоритет).
    :type priority: Optional[str]
    :param sort_by: Поле сортировки ('id', 'priority', 'deadline', 'status').
    :type sort_by: str
    :param reverse: Направление сортировки (True — по убыванию).
    :type reverse: bool
    :raises ValueError: Если указаны некорректные даты, статус или приоритет.
    :return: Отфильтрованный и отсортированный список задач.
    :rtype: List[Dict[str, Any]]
    """

    query = 'SELECT * FROM tasks'
    filters: List[str] = []
    params: List[Any] = []

    dt_from: Optional[datetime] = parse_date(date_from) if date_from else None
    dt_to: Optional[datetime] = parse_date(date_to) if date_to else None

    if dt_from and dt_to and dt_from > dt_to:
        raise ValueError('Начальная дата не может быть позже конечной.')

    if status and status != 'Все':
        if status not in STATUSES:
            raise ValueError(f'Недопустимый статус: {status}')
        filters.append('status = ?')
        params.append(status)

    if priority and priority != 'Все':
        if priority not in PRIORITIES:
            raise ValueError(f'Недопустимый приоритет: {priority}')
        filters.append('priority = ?')
        params.append(priority)

    if filters:
        query += ' WHERE ' + ' AND '.join(filters)

    tasks = db.fetchall(query, tuple(params))

    if dt_from:
        tasks = [t for t in tasks if parse_date(t['deadline']) >= dt_from]
    if dt_to:
        tasks = [t for t in tasks if parse_date(t['deadline']) <= dt_to]

    if sort_by == 'priority':
        tasks = sorted(tasks, key=lambda t: PRIORITY_ORDER.get(t['priority'], 0), reverse=reverse)
    elif sort_by == 'status':
        tasks = sorted(tasks, key=lambda t: STATUS_ORDER.get(t['status'], 0), reverse=reverse)
    elif sort_by == 'deadline':
        tasks = sorted(tasks, key=lambda t: parse_date(t['deadline']), reverse=reverse)
    else:
        tasks = sorted(tasks, key=lambda t: t['id'], reverse=reverse)

    return tasks