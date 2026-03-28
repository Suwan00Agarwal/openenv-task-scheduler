import time
import requests


BASE_URL = "http://127.0.0.1:8000"
MAX_STEPS = 50


def reset_env(difficulty: str):
    response = requests.post(
        f"{BASE_URL}/reset",
        json={"config": {"difficulty": difficulty}},
    )
    response.raise_for_status()
    return response.json()


def step_env(action):
    response = requests.post(f"{BASE_URL}/step", json={"action": action})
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


def run_episode(difficulty: str):
    reset_result = reset_env(difficulty)
    observation = reset_result["observation"]
    total_reward = reset_result["reward"]
    done = reset_result["done"]
    step_count = 0

    while not done and step_count < MAX_STEPS:
        action = choose_action(observation)
        step_result = step_env(action)

        observation = step_result["observation"]
        total_reward += step_result["reward"]
        done = step_result["done"]
        step_count += 1

    return {
        "difficulty": difficulty,
        "steps": step_count,
        "total_reward": round(total_reward, 4),
        "final_score": observation.get("score", 0.0),
        "done": done,
    }


def main():
    difficulties = ["easy", "medium", "hard"]

    print("Running baseline evaluation...")
    print("=" * 60)

    results = []
    for difficulty in difficulties:
        result = run_episode(difficulty)
        results.append(result)

        print(f"Difficulty: {result['difficulty']}")
        print(f"Steps: {result['steps']}")
        print(f"Total Reward: {result['total_reward']}")
        print(f"Final Score: {result['final_score']}")
        print(f"Done: {result['done']}")
        print("-" * 60)

    avg_score = sum(r["final_score"] for r in results) / len(results)
    print(f"Average Score Across Difficulties: {round(avg_score, 4)}")


if __name__ == "__main__":
    main()