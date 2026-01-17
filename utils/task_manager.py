import json
import datetime
import os


class TaskManager:
    """A simple JSON-based task management system for creating, editing, and tracking tasks.

    This class provides a structured interface to manage a list of tasks stored in a JSON file.
    Each task has a unique ID, title, description, creation timestamp, deadline (as an ISO-formatted date),
    and a completion status. The manager supports adding, deleting, editing, marking tasks as completed/incomplete,
    and persisting all changes automatically to disk.

    Upon initialization, it loads existing tasks from the specified JSON file (or creates an empty list if the file
    is missing or empty). All modifications are immediately saved back to the file via `save_tasks()`.

    Attributes:
        filename (str): Path to the JSON file used for task persistence. Defaults to 'task_list.json'.
        tasks (list): In-memory list of task dictionaries. Each task must contain: 'id', 'title',
                      'description', 'created', 'deadline' (ISO 8601 strings), and 'completed' (bool).

    Public Methods:
        add_task(parameter_list)       — Adds a new task.
        delete_task(task_id)           — Removes a task by ID.
        edit_task(task_id, params)     — Updates title, description, and deadline of a task.
        perform_task(task_id, bool)    — Marks a task as completed or not.
        load_task(task_id)             — Retrieves a task by ID (returns None if not found).
        get_next_id()                  — Returns the next available unique task ID.

    Private Methods:
        _load_json()                   — Loads tasks from the JSON file, handling missing/empty files.
        save_tasks()                   — Saves current tasks to the JSON file with pretty formatting.

    Example:
        tm = TaskManager("my_tasks.json")
        tm.add_task(["Buy groceries", "Milk, eggs, bread", 2])  # due in 2 days
        tm.perform_task(1, True)  # mark task #1 as done
    """

    def __init__(self, filename: str = "task_list.json"):
        self.data = {}
        self.filename = filename
        self.tasks = self._load_json()

    def _load_json(self):
        """Loads and returns task data from a JSON file, handling missing or empty files gracefully.

        This private method checks if the file specified by `self.filename` exists and is non-empty.
        If the file does not exist or has zero size, it returns an empty list to indicate no tasks.
        Otherwise, it reads the file using UTF-8 encoding and parses its contents as JSON.
        The method assumes the file contains a JSON array (list) of task objects.

        Returns:
            list: A list of task dictionaries if the file exists and is valid; otherwise, an empty list.

        Side Effects:
            Reads from the filesystem at `self.filename`.
        """
        if not os.path.exists(self.filename):
            return []

        if os.path.getsize(self.filename) == 0:
            return []

        with open(self.filename, "r", encoding="utf-8") as f:
            return json.load(f)

    def add_task(self, parameter_list: list):
        """Adds a new task to the task list using provided parameters and saves the updated list.

        This method unpacks a list containing the task's title, description, and deadline (as an integer
        representing days from today). It automatically sets the creation timestamp to the current date
        and time, calculates the absolute deadline by adding the specified number of days, assigns a unique
        ID using `get_next_id()`, marks the task as incomplete, and appends it to the internal `tasks` list.
        Finally, it persists the updated task list by calling `save_tasks()`.

        Args:
            parameter_list (list): A list with exactly three elements in the following order:
                - title (str): The title or name of the task.
                - description (str): A detailed description of the task.
                - deadline (int): Number of days from today until the task is due.

        Raises:
            ValueError: If `parameter_list` does not contain exactly three elements or if the deadline
                        is not an integer (implicitly, due to timedelta usage).
        """
        title, description, deadline = parameter_list
        created_at = datetime.datetime.today()
        deadline = created_at + datetime.timedelta(days=deadline)

        task = {
            "id": self.get_next_id(),
            "title": title,
            "description": description,
            "created": created_at.isoformat(),
            "deadline": deadline.isoformat(),
            "completed": False,
        }
        self.tasks.append(task)
        self.save_tasks()

    def delete_task(self, task_id: int):
        """Deletes a task with the specified ID from the task list and saves the updated list.

        This method attempts to load a task by its ID using `load_task(task_id)`. If no such task exists,
        it raises a `ValueError`. Otherwise, it removes the task from the internal `self.tasks` list
        and persists the change by calling `save_tasks()`.

        Args:
            task_id (int): The unique identifier of the task to be deleted.

        Raises:
            ValueError: If no task with the given `task_id` exists.
        """
        task = self.load_task(task_id)
        if not task:
            raise ValueError(f"No task w/ id: {task_id}")

        self.tasks.remove(task)
        self.save_tasks()

    def edit_task(self, task_id: int, parameter_list: list):
        """Updates an existing task's title, description, and deadline based on new input.

        The method locates a task by its ID using `load_task(task_id)`. If the task does not exist,
        it raises a `ValueError`. Otherwise, it unpacks `parameter_list` into `title`, `description`,
        and `days` (number of days from the original creation date to set as the new deadline).
        The new deadline is computed by adding `days` to the task's original creation timestamp.
        The task dictionary is then updated in-place with the new values, and changes are persisted
        via `save_tasks()`.

        Args:
            task_id (int): The unique identifier of the task to edit.
            parameter_list (list): A list of exactly three elements:
                - title (str): New title for the task.
                - description (str): New description for the task.
                - days (int): Number of days from the original creation date to set as the new deadline.

        Raises:
            ValueError: If no task with the given `task_id` exists.
            ValueError: Implicitly if `parameter_list` does not contain exactly three elements
                        or if `days` is not an integer compatible with `timedelta`.

        Side Effects:
            Modifies the task in `self.tasks` and overwrites the task file on disk.
        """
        task = self.load_task(task_id)
        if not task:
            raise ValueError(f"No task w/ id: {task_id}")
        title, description, days = parameter_list

        created_at = datetime.datetime.fromisoformat(task["created"])
        new_deadline = created_at + datetime.timedelta(days=days)

        task.update(
            {
                "title": title,
                "description": description,
                "deadline": new_deadline.isoformat(),
            }
        )
        self.save_tasks()

    def load_task(self, task_id: int):
        """Retrieves a task dictionary by its unique ID from the internal task list.

        This method iterates through `self.tasks` and returns the first task whose 'id' matches
        the provided `task_id`. If no such task exists, it returns `None`.

        Args:
            task_id (int): The unique identifier of the task to retrieve.

        Returns:
            dict or None: The task dictionary if found; otherwise, `None`.
        """
        for task in self.tasks:
            if task["id"] == task_id:
                return task

    def perform_task(self, task_id: int, perform: bool):
        """Marks a task as completed or incomplete based on the `perform` flag.

        The method finds a task by its ID using `load_task(task_id)`. If the task does not exist,
        it raises a `ValueError`. Otherwise, it updates the task’s 'completed' status to the boolean
        value of `perform` and saves the updated task list to disk via `save_tasks()`.

        Args:
            task_id (int): The unique identifier of the task to update.
            perform (bool): Desired completion status—`True` to mark as done, `False` to mark as undone.

        Raises:
            ValueError: If no task with the given `task_id` exists.

        Side Effects:
            Modifies the 'completed' field of the task in `self.tasks` and overwrites the task file.
        """
        task = self.load_task(task_id)
        if not task:
            raise ValueError(f"No task w/ id: {task_id}")

        task.update({"completed": perform})
        self.save_tasks()

    def get_next_id(self):
        """Generates the next unique numeric ID for a new task based on existing tasks.

        If the task list (`self.tasks`) is empty, it returns 1. Otherwise, it finds the maximum
        'id' value among all existing tasks and returns that value incremented by 1.

        Returns:
            int: The next available task ID (always ≥ 1).
        """
        if not self.tasks:
            return 1
        return max(task["id"] for task in self.tasks) + 1

    def save_tasks(self):
        """Saves the current list of tasks to a JSON file specified by `self.filename`.

        The method writes the `self.tasks` list to disk in JSON format with an indentation of 2 spaces
        for human readability. The file path is determined by the instance attribute `self.filename`.
        """
        with open(self.filename, "w") as f:
            json.dump(self.tasks, f, indent=2)

    def raise_task(self):
        pass
