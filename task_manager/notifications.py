# for notification service i use schedule & win11toast
from task_manager import TaskManager
import schedule
import time
import json
from win11toast import toast


# toast('Hello', 'Click a button', buttons=['Approve', 'Dismiss', 'Other'])


# 1. рекурсивно пройдемся по всем задачам статус которых стоит completed: False
# 2. получиим их deadline.
# 3. установим напоминание за неделю до назначенной даты
# 4. установим напоминание за день до назначенной даты
# 5. установим напоминание каждый час в день назначенной даты
# 6. запустим фоновый воркер
# 7. отобразим все уведомления которые будут содержать (Имя задачи. и описание того что нужно сделать, через сколько)
# 8. прикрепим к напоминанию кнопку отметить выполненной (utils.task_manager.TaskManager().perform_task(True))


class Notifications(TaskManager):
    def __init__(self, filename="task_list.json"):
        super().__init__(filename)

        self.uncompleted_task_list = []
        self._load_uncompleted_task()

    def _load_uncompleted_task(self):
        for task in self.tasks:
            if not task["completed"]:
                self.uncompleted_task_list.append(task)
