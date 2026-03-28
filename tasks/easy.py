from server.models import WorkTask


def get_easy_tasks():
    return [
        WorkTask(
            task_id="task_1",
            name="Reply to client emails",
            duration=2,
            priority=2,
            deadline=5,
        ),
        WorkTask(
            task_id="task_2",
            name="Prepare daily report",
            duration=3,
            priority=3,
            deadline=6,
        ),
        WorkTask(
            task_id="task_3",
            name="Update team tracker",
            duration=1,
            priority=1,
            deadline=4,
        ),
    ]