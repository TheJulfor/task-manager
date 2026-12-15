# Менеджер задач Python

Приложение с графическим интерфейсом для управления личными задачами.

## Стек

Python 3.10+, SQLite (`sqlite3`), Tkinter (`tkinter` и `ttk`), `datetime`, `typing`

## Структура проекта

| Файл | Назначение |
|------|------------|
| `main.py` | Графический интерфейс (`TaskManagerApp`, `TaskDialog`), точка входа |
| `logic.py` | Валидация данных, операции с задачами, фильтрация и сортировка |
| `db.py` | Функции для работы с базой данных SQLite (`init_db`, `execute`, `fetchone`, `fetchall`) |
| `data.db` | Файл базы данных SQLite (создается автоматически при первом запуске) |

## Установка

Дополнительные библиотеки устанавливать не требуется.

```bash
git clone https://github.com/TheJulfor/task-manager.git
cd task-manager