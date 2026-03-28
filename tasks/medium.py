from server.models import WorkTask


def get_medium_tasks():
    return [
        WorkTask(
            task_id="task_1",
            name="Analyze sales data",
            duration=3,
            priority=3,
            deadline=5,
        ),
        WorkTask(
            task_id="task_2",
            name="Prepare client presentation",
            duration=2,
            priority=5,
            deadline=4,
        ),
        WorkTask(
            task_id="task_3",
            name="Schedule stakeholder meeting",
            duration=1,
            priority=2,
            deadline=3,
        ),
        WorkTask(
            task_id="task_4",
            name="Review budget sheet",
            duration=2,
            priority=4,
            deadline=6,
        ),
    ]