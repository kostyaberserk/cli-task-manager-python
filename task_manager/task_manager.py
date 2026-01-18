import json
import datetime
import os


class TaskManager:
    def __init__(self, filename: str = "task_list.json"):
        self.data = {}
        self.filename = filename
        self.tasks = self._load_json()

    def _load_json(self):
        if not os.path.exists(self.filename):
            return []

        if os.path.getsize(self.filename) == 0:
            return []

        with open(self.filename, "r", encoding="utf-8") as f:
            return json.load(f)

    def add_task(self, parameter_list: list, notification: list = None):
        title, description, deadline = parameter_list
        created_at = datetime.datetime.today()
        deadline = created_at + datetime.timedelta(days=deadline)
        if notification is None:
            notification = []

        allow_notification, schedule_notification = notification

        if schedule_notification not in ("everyday", "everyhour", None):
            raise ValueError("Schedule can be only: everyday or everyhour")

        task = {
            "id": self.get_next_id(),
            "title": title,
            "description": description,
            "created": created_at.isoformat(),
            "deadline": deadline.isoformat(),
            "completed": False,
            "completed_date": "",
            "notification": [allow_notification, schedule_notification],
        }
        self.tasks.append(task)
        self.save_tasks()

    def delete_task(self, task_id: int):
        task = self.load_task(task_id)
        if not task:
            raise ValueError(f"No task w/ id: {task_id}")

        self.tasks.remove(task)
        self.save_tasks()

    def edit_task(self, task_id: int, parameter_list: list):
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
        for task in self.tasks:
            if task["id"] == task_id:
                return task

    def perform_task(self, task_id: int, perform: bool):
        task = self.load_task(task_id)
        if not task:
            raise ValueError(f"No task w/ id: {task_id}")
        completed_date = datetime.datetime.today().isoformat()

        task.update({"completed_date": completed_date, "completed": perform})

        self.save_tasks()

    def get_next_id(self):
        if not self.tasks:
            return 1
        return max(task["id"] for task in self.tasks) + 1

    def save_tasks(self):
        with open(self.filename, "w") as f:
            json.dump(self.tasks, f, indent=2)

    def load_tasks(self):
        return self.tasks
