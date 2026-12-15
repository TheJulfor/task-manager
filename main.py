import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Dict, List, Optional
import db
import logic

COLUMN_TITLES: Dict[str, str] = {
    'id': 'ID',
    'title': 'Название',
    'description': 'Описание',
    'priority': 'Приоритет',
    'deadline': 'Срок',
    'status': 'Статус',
}
SORTABLE_COLUMNS = ('id', 'priority', 'deadline', 'status')

class TaskDialog(tk.Toplevel):
    """Диалоговое окно для добавления или редактирования задачи."""

    def __init__(self, parent: tk.Tk, title: str, task_data: Optional[Dict[str, Any]] = None) -> None:
        """Инициализирует диалоговое окно задачи.

        :param parent: Родительское окно приложения.
        :type parent: tk.Tk
        :param title: Заголовок диалогового окна.
        :type title: str
        :param task_data: Данные редактируемой задачи (None при создании новой).
        :type task_data: Optional[Dict[str, Any]]
        """

        super().__init__(parent)
        self.title(title)
        self.geometry('420x360')
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.result: Optional[Dict[str, str]] = None
        self.task_data = task_data

        self._create_widgets()
        if self.task_data:
            self._fill_data()

    def _create_widgets(self) -> None:
        """Создает и размещает элементы формы ввода данных задачи."""

        frame = ttk.Frame(self, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text='Название:').grid(row=0, column=0, sticky=tk.W, pady=5)
        self.title_entry = ttk.Entry(frame, width=38)
        self.title_entry.grid(row=0, column=1, sticky=tk.EW, pady=5)

        ttk.Label(frame, text='Описание:').grid(row=1, column=0, sticky=tk.NW, pady=5)
        self.desc_text = tk.Text(frame, width=30, height=5)
        self.desc_text.grid(row=1, column=1, sticky=tk.EW, pady=5)

        ttk.Label(frame, text='Приоритет:').grid(row=2, column=0, sticky=tk.W, pady=5)
        self.priority_combo = ttk.Combobox(frame, values=logic.PRIORITIES, state='readonly', width=35)
        self.priority_combo.current(1)
        self.priority_combo.grid(row=2, column=1, sticky=tk.EW, pady=5)

        ttk.Label(frame, text='Срок (ДД.ММ.ГГГГ):').grid(row=3, column=0, sticky=tk.W, pady=5)
        self.deadline_entry = ttk.Entry(frame, width=38)
        self.deadline_entry.grid(row=3, column=1, sticky=tk.EW, pady=5)

        ttk.Label(frame, text='Статус:').grid(row=4, column=0, sticky=tk.W, pady=5)
        self.status_combo = ttk.Combobox(frame, values=logic.STATUSES, state='readonly', width=35)
        self.status_combo.current(0)
        self.status_combo.grid(row=4, column=1, sticky=tk.EW, pady=5)

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=15)

        ttk.Button(btn_frame, text='Сохранить', command=self._on_save).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text='Отмена', command=self.destroy).pack(side=tk.LEFT, padx=5)

        frame.columnconfigure(1, weight=1)

    def _fill_data(self) -> None:
        """Заполняет поля формы текущими данными редактируемой задачи."""

        if not self.task_data:
            return
        self.title_entry.insert(0, self.task_data['title'])
        self.desc_text.insert('1.0', self.task_data['description'])
        self.priority_combo.set(self.task_data['priority'])
        self.deadline_entry.insert(0, self.task_data['deadline'])
        self.status_combo.set(self.task_data['status'])

    def _on_save(self) -> None:
        """Валидирует введенные данные, сохраняет результат и закрывает окно."""

        title = self.title_entry.get()
        description = self.desc_text.get('1.0', tk.END).strip()
        priority = self.priority_combo.get()
        deadline = self.deadline_entry.get().strip()
        status = self.status_combo.get()

        try:
            logic.validate_task_data(title, priority, deadline, status)
        except ValueError as err:
            messagebox.showerror('Ошибка ввода', str(err), parent=self)
            return

        self.result = {
            'title': title,
            'description': description,
            'priority': priority,
            'deadline': deadline,
            'status': status,
        }
        self.destroy()

class TaskManagerApp(tk.Tk):
    """Главное окно приложения."""

    def __init__(self) -> None:
        """Инициализирует главное окно, базу данных и загружает список задач."""

        super().__init__()
        self.title('Менеджер задач')
        self.geometry('950x580')
        self.minsize(850, 460)

        self.sort_by: str = 'id'
        self.sort_reverse: bool = False

        db.init_db()
        self._create_widgets()
        self._update_headings()
        self.refresh_tasks()

    def _create_widgets(self) -> None:
        """Создает панель фильтров, таблицу задач и панель кнопок управления."""

        filter_frame = ttk.LabelFrame(self, text='Фильтры', padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=(10, 0))

        ttk.Label(filter_frame, text='Срок от:').grid(row=0, column=0, sticky=tk.W, padx=(0, 4))
        self.date_from_entry = ttk.Entry(filter_frame, width=11)
        self.date_from_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 10))

        ttk.Label(filter_frame, text='до:').grid(row=0, column=2, sticky=tk.W, padx=(0, 4))
        self.date_to_entry = ttk.Entry(filter_frame, width=11)
        self.date_to_entry.grid(row=0, column=3, sticky=tk.W, padx=(0, 10))

        ttk.Label(filter_frame, text='Статус:').grid(row=0, column=4, sticky=tk.W, padx=(0, 4))
        self.status_filter = ttk.Combobox(filter_frame, values=('Все',) + logic.STATUSES, state='readonly', width=12)
        self.status_filter.set('Все')
        self.status_filter.grid(row=0, column=5, sticky=tk.W, padx=(0, 10))

        ttk.Label(filter_frame, text='Приоритет:').grid(row=0, column=6, sticky=tk.W, padx=(0, 4))
        self.priority_filter = ttk.Combobox(filter_frame, values=('Все',) + logic.PRIORITIES, state='readonly', width=10)
        self.priority_filter.set('Все')
        self.priority_filter.grid(row=0, column=7, sticky=tk.W, padx=(0, 12))

        ttk.Button(filter_frame, text='Применить', command=self.refresh_tasks).grid(row=0, column=8, padx=(0, 5))
        ttk.Button(filter_frame, text='Сбросить', command=self.reset_filters).grid(row=0, column=9)

        table_frame = ttk.Frame(self, padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = tuple(COLUMN_TITLES.keys())
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', selectmode='browse')

        for col, title in COLUMN_TITLES.items():
            if col in SORTABLE_COLUMNS:
                self.tree.heading(col, text=title, command=lambda c=col: self.sort_by_column(c))
            else:
                self.tree.heading(col, text=title)

        self.tree.column('id', width=55, anchor=tk.CENTER)
        self.tree.column('title', width=180)
        self.tree.column('description', width=270)
        self.tree.column('priority', width=110, anchor=tk.CENTER)
        self.tree.column('deadline', width=115, anchor=tk.CENTER)
        self.tree.column('status', width=115, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = ttk.Frame(self, padding=(10, 0, 10, 10))
        btn_frame.pack(fill=tk.X)

        ttk.Button(btn_frame, text='Добавить', command=self.add_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text='Редактировать', command=self.edit_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text='Удалить', command=self.delete_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text='Обновить', command=self.refresh_tasks).pack(side=tk.RIGHT, padx=5)

    def _update_headings(self) -> None:
        """Обновляет заголовки колонок таблицы с учетом активной сортировки."""

        for col, title in COLUMN_TITLES.items():
            if col == self.sort_by:
                arrow = ' ▼' if self.sort_reverse else ' ▲'
                self.tree.heading(col, text=title + arrow)
            else:
                self.tree.heading(col, text=title)

    def sort_by_column(self, col: str) -> None:
        """Переключает поле или направление сортировки при клике по заголовку колонки.

        :param col: Имя колонки для сортировки.
        :type col: str
        """

        if self.sort_by == col:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_by = col
            self.sort_reverse = False
        self._update_headings()
        self.refresh_tasks()

    def _get_selected_task_id(self) -> Optional[int]:
        """Возвращает ID выбранной в таблице задачи.

        :return: ID выбранной задачи или None, если строка не выделена.
        :rtype: Optional[int]
        """

        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning('Внимание', 'Выберите задачу в таблице.')
            return None
        values = self.tree.item(selected[0], 'values')
        return int(values[0])

    def _populate_table(self, tasks: List[Dict[str, Any]]) -> None:
        """Очищает таблицу и заполняет её переданным списком задач.

        :param tasks: Список словарей с задачами.
        :type tasks: List[Dict[str, Any]]
        """

        for item in self.tree.get_children():
            self.tree.delete(item)
        for task in tasks:
            self.tree.insert(
                '',
                tk.END,
                values=(
                    task['id'],
                    task['title'],
                    task['description'],
                    task['priority'],
                    task['deadline'],
                    task['status'],
                ),
            )

    def refresh_tasks(self) -> None:
        """Загружает задачи с учетом текущих фильтров и сортировки и обновляет таблицу."""

        date_from = self.date_from_entry.get().strip() or None
        date_to = self.date_to_entry.get().strip() or None
        status = self.status_filter.get()
        priority = self.priority_filter.get()

        try:
            tasks = logic.get_filtered_tasks(
                date_from=date_from,
                date_to=date_to,
                status=status,
                priority=priority,
                sort_by=self.sort_by,
                reverse=self.sort_reverse,
            )
            self._populate_table(tasks)
        except ValueError as err:
            messagebox.showerror('Ошибка фильтрации', str(err))

    def reset_filters(self) -> None:
        """Сбрасывает все фильтры и сортировку к значениям по умолчанию."""

        self.date_from_entry.delete(0, tk.END)
        self.date_to_entry.delete(0, tk.END)
        self.status_filter.set('Все')
        self.priority_filter.set('Все')
        self.sort_by = 'id'
        self.sort_reverse = False
        self._update_headings()
        self.refresh_tasks()

    def add_task(self) -> None:
        """Открывает окно создания новой задачи и сохраняет её в базу данных."""

        dialog = TaskDialog(self, 'Добавить задачу')
        self.wait_window(dialog)
        if dialog.result:
            try:
                logic.add_task(
                    title=dialog.result['title'],
                    description=dialog.result['description'],
                    priority=dialog.result['priority'],
                    deadline=dialog.result['deadline'],
                    status=dialog.result['status'],
                )
                self.refresh_tasks()
            except ValueError as err:
                messagebox.showerror('Ошибка', str(err))

    def edit_task(self) -> None:
        """Открывает окно редактирования выбранной задачи и сохраняет изменения."""

        task_id = self._get_selected_task_id()
        if task_id is None:
            return
        task_data = logic.get_task_by_id(task_id)
        if not task_data:
            messagebox.showerror('Ошибка', 'Задача не найдена.')
            return

        dialog = TaskDialog(self, 'Редактировать задачу', task_data)
        self.wait_window(dialog)
        if dialog.result:
            try:
                logic.update_task(
                    task_id=task_id,
                    title=dialog.result['title'],
                    description=dialog.result['description'],
                    priority=dialog.result['priority'],
                    deadline=dialog.result['deadline'],
                    status=dialog.result['status'],
                )
                self.refresh_tasks()
            except ValueError as err:
                messagebox.showerror('Ошибка', str(err))

    def delete_task(self) -> None:
        """Удаляет выбранную задачу после подтверждения пользователя."""

        task_id = self._get_selected_task_id()
        if task_id is None:
            return
        if messagebox.askyesno('Подтверждение', f'Удалить задачу #{task_id}?'):
            logic.delete_task(task_id)
            self.refresh_tasks()

if __name__ == '__main__':
    app = TaskManagerApp()
    app.mainloop()