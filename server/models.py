from typing import List, Optional, Literal

from openenv.core.env_server import Action, Observation, State


class WorkTask(State):
    task_id: str
    name: str
    duration: int
    priority: int
    deadline: int
    progress: int = 0
    completed: bool = False
    depends_on: List[str] = []
    completion_time: Optional[int] = None


class SchedulerAction(Action):
    action_type: Literal["work", "advance", "idle"]
    task_id: Optional[str] = None
    effort: int = 1


class SchedulerObservation(Observation):
    message: str
    current_time: int
    remaining_tasks: int
    completed_tasks: int
    available_task_ids: List[str] = []
    reward: float = 0.0
    done: bool = False
    score: float = 0.0


class SchedulerState(State):
    current_time: int = 0
    max_time: int = 8
    total_reward: float = 0.0
    tasks: List[WorkTask] = []
    last_message: str = "Environment not started."
    done: bool = False
    score: float = 0.0

class ResetConfig(State):
    difficulty: str = "easy"