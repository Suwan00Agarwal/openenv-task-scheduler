from openenv.core.env_server import create_fastapi_app
import uvicorn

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


def main():
    uvicorn.run("server.app:app", host="0.0.0.0", port=7860)


if __name__ == "__main__":
    main()