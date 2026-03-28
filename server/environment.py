from typing import List

from server.models import (
    WorkTask,
    SchedulerAction,
    SchedulerObservation,
    SchedulerState,
    ResetConfig
)
from tasks.easy import get_easy_tasks
from tasks.medium import get_medium_tasks
from tasks.hard import get_hard_tasks
from openenv.core.env_server import Environment
from tasks.grader import compute_score

class TaskSchedulerEnvironment(Environment):
    def __init__(self, difficulty: str = "easy"):
        super().__init__()
        self.difficulty = difficulty
        self._state = SchedulerState(
            current_time=0,
            max_time=8,
            total_reward=0.0,
            tasks=[],
            last_message="Environment not started.",
            done=False,
        )
        self.reset()

    def _load_tasks(self) -> List[WorkTask]:
        if self.difficulty == "easy":
            return get_easy_tasks()
        if self.difficulty == "medium":
            return get_medium_tasks()
        if self.difficulty == "hard":
            return get_hard_tasks()
        raise ValueError(f"Unsupported difficulty: {self.difficulty}")

    def _get_task_by_id(self, task_id: str) -> WorkTask | None:
        for task in self._state.tasks:
            if task.task_id == task_id:
                return task
        return None

    def _dependencies_satisfied(self, task: WorkTask) -> bool:
        if not task.depends_on:
            return True

        for dep_id in task.depends_on:
            dep_task = self._get_task_by_id(dep_id)
            if dep_task is None or not dep_task.completed:
                return False
        return True

    def _available_tasks(self) -> List[WorkTask]:
        available = []
        for task in self._state.tasks:
            if not task.completed and self._dependencies_satisfied(task):
                available.append(task)
        return available

    def _count_completed_tasks(self) -> int:
        return sum(1 for task in self._state.tasks if task.completed)

    def _count_remaining_tasks(self) -> int:
        return sum(1 for task in self._state.tasks if not task.completed)

    def _build_observation(self, message: str, reward: float) -> SchedulerObservation:
        return SchedulerObservation(
            message=message,
            current_time=self._state.current_time,
            remaining_tasks=self._count_remaining_tasks(),
            completed_tasks=self._count_completed_tasks(),
            available_task_ids=[task.task_id for task in self._available_tasks()],
            reward=reward,
            done=self._state.done,
            score=self._state.score,
        )

    def reset(self, config: dict | None = None) -> SchedulerObservation:
        if config is not None and "difficulty" in config:
            self.difficulty = config["difficulty"]
        self._state = SchedulerState(
            current_time=0,
            max_time=8,
            total_reward=0.0,
            tasks=self._load_tasks(),
            last_message="Environment reset successfully.",
            done=False,
            score=0.0,
        )
        return self._build_observation(
            message="Environment reset successfully.",
            reward=0.0,
        )

    @property
    def state(self) -> SchedulerState:
        return self._state

    def step(self, action: SchedulerAction) -> SchedulerObservation:
        if self._state.done:
            return self._build_observation(
                message="Episode already finished. Please reset the environment.",
                reward=0.0,
            )

        reward = 0.0
        message = "Action processed."

        if action.action_type == "idle":
            self._state.current_time += 1
            reward -= 0.2
            message = "Agent idled for one time unit."

        elif action.action_type == "advance":
            self._state.current_time += 1
            reward -= 0.1
            message = "Time advanced by one unit."

        elif action.action_type == "work":
            if not action.task_id:
                reward -= 1.0
                message = "Invalid action: task_id is required for work action."
            else:
                task = self._get_task_by_id(action.task_id)

                if task is None:
                    reward -= 1.0
                    message = f"Task {action.task_id} does not exist."

                elif task.completed:
                    reward -= 0.5
                    message = f"Task {action.task_id} is already completed."

                elif not self._dependencies_satisfied(task):
                    reward -= 1.5
                    message = f"Dependencies not satisfied for task {action.task_id}."

                else:
                    effort = max(1, action.effort)
                    old_progress = task.progress
                    task.progress += effort
                    self._state.current_time += 1

                    actual_progress = task.progress - old_progress
                    reward += 0.5 * actual_progress
                    message = f"Worked on task {task.task_id}."

                    if task.progress >= task.duration:
                        task.completed = True
                        task.progress = task.duration
                        task.completion_time = self._state.current_time

                        completion_bonus = 2.0 + (0.5 * task.priority)

                        if task.completion_time <= task.deadline:
                            completion_bonus += 1.5
                            message = f"Completed task {task.task_id} before deadline."
                        else:
                            completion_bonus -= 1.0
                            message = f"Completed task {task.task_id}, but after deadline."

                        reward += completion_bonus
        else:
            reward -= 1.0
            message = f"Unknown action type: {action.action_type}"

        for task in self._state.tasks:
            if (
                not task.completed
                and self._state.current_time > task.deadline
            ):
                reward -= 0.1 * task.priority

        if self._count_completed_tasks() == len(self._state.tasks):
            self._state.done = True
            reward += 5.0
            message += " All tasks completed."
            self._state.score = compute_score(self._state)

        elif self._state.current_time >= self._state.max_time:
            self._state.done = True
            message += " Maximum time reached."
            self._state.score = compute_score(self._state)

        self._state.total_reward += reward
        self._state.last_message = message

        return self._build_observation(message=message, reward=reward)