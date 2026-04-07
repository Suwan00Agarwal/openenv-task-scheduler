def compute_score(state) -> float:
    tasks = state.tasks

    if not tasks:
        return 0.0001

    total_tasks = len(tasks)
    completed_tasks = sum(1 for task in tasks if task.completed)
    completion_ratio = completed_tasks / total_tasks

    on_time_completed = sum(
        1
        for task in tasks
        if task.completed
        and task.completion_time is not None
        and task.completion_time <= task.deadline
    )
    on_time_ratio = on_time_completed / total_tasks

    total_priority = sum(task.priority for task in tasks)
    completed_priority = sum(task.priority for task in tasks if task.completed)
    priority_ratio = completed_priority / total_priority if total_priority > 0 else 0.0

    score = (
        0.4 * completion_ratio
        + 0.3 * on_time_ratio
        + 0.3 * priority_ratio
    )

    # Force strict open interval (0, 1)
    epsilon = 0.0001
    score = max(epsilon, min(score, 1.0 - epsilon))

    return round(score, 4)