from server.models import WorkTask


def get_hard_tasks():
    return [
        WorkTask(
            task_id="task_1",
            name="Collect project requirements",
            duration=2,
            priority=4,
            deadline=3,
        ),
        WorkTask(
            task_id="task_2",
            name="Draft project proposal",
            duration=3,
            priority=5,
            deadline=6,
            depends_on=["task_1"],
        ),
        WorkTask(
            task_id="task_3",
            name="Prepare implementation plan",
            duration=2,
            priority=4,
            deadline=7,
            depends_on=["task_2"],
        ),
        WorkTask(
            task_id="task_4",
            name="Send proposal to stakeholders",
            duration=1,
            priority=5,
            deadline=8,
            depends_on=["task_2"],
        ),
        WorkTask(
            task_id="task_5",
            name="Create risk assessment",
            duration=2,
            priority=3,
            deadline=7,
            depends_on=["task_1"],
        ),
    ]