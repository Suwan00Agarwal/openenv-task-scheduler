from openenv.core.env_server import create_fastapi_app

from server.environment import TaskSchedulerEnvironment
from server.models import SchedulerAction, SchedulerObservation


_shared_env = TaskSchedulerEnvironment(difficulty="easy")


def get_env():
    return _shared_env


app = create_fastapi_app(
    get_env,
    SchedulerAction,
    SchedulerObservation,
)