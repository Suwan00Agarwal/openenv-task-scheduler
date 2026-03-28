import time
import requests


BASE_URL = "http://127.0.0.1:8000"
MAX_STEPS = 50


def reset_env():
    response = requests.post(f"{BASE_URL}/reset")
    response.raise_for_status()
    return response.json()


def step_env(action):
    response = requests.post(f"{BASE_URL}/step", json={"action": action})
    response.raise_for_status()
    return response.json()


def get_state():
    response = requests.get(f"{BASE_URL}/state")
    response.raise_for_status()
    return response.json()


def choose_action(observation):
    available = observation.get("available_task_ids", [])

    if available:
        return {
            "action_type": "work",
            "task_id": available[0],
            "effort": 1,
        }

    return {
        "action_type": "advance",
        "task_id": None,
        "effort": 1,
    }


def run_episode():
    reset_result = reset_env()
    observation = reset_result["observation"]
    print("Reset observation:", reset_result)

    step_count = 0
    total_reward = reset_result["reward"]
    final_done = reset_result["done"]

    while not final_done and step_count < MAX_STEPS:
        action = choose_action(observation)
        step_result = step_env(action)
        total_reward += step_result["reward"]

        observation = step_result["observation"]
        final_done = step_result["done"]
        step_count += 1

        print(f"Step {step_count}")
        print("Action:", action)
        print("Step result:", step_result)
        print("-" * 50)

        time.sleep(0.2)

    if step_count >= MAX_STEPS:
        print("Stopped due to max step limit.")

    final_score = observation.get("score", 0.0)

    print("Episode finished.")
    print("Total steps:", step_count)
    print("Final total reward:", total_reward)
    print("Final done status:", final_done)
    print("Final normalized score:", final_score)


if __name__ == "__main__":
    run_episode()