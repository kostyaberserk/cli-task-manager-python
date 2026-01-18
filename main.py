from ast import Delete
from task_manager.task_manager import TaskManager

tm = TaskManager()


while True:
    table = (
        """1. Add task\n2. Edit task\n3. Perform task\n4. Delete task\n5. List tasks"""
    )
    print(table)
    value = input("Select: ")

    match value:
        case "1":
            task_name = input("Title: ")
            task_description = input("Description: ")
            task_deadline = input("Deadline: ")
            task_notifications = input("Notifications: ")
            if task_notifications == True:  # noqa: E712
                task_schedule = input("Schedule: evereday | everyhour")
                tm.add_task(
                    [task_name, task_description, int(task_deadline)],
                    [task_notifications, task_schedule],
                )

            tm.add_task(
                [task_name, task_description, int(task_deadline)], [False, None]
            )

        case "2":
            task_id = input("Id: ")
            task_name = input("Title: ")
            task_description = input("Description: ")
            task_deadline = input("Deadline: ")
            tm.edit_task(
                int(task_id), [task_name, task_description, int(task_deadline)]
            )

        case "3":
            task_id = input("Id: ")
            tm.perform_task(int(task_id), True)

        case "4":
            task_id = input("Id: ")
            tm.delete_task(int(task_id))

        case "5":
            tasks = tm.load_tasks()
            print("Task list: ")
