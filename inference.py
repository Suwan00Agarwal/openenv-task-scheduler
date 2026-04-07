import os
import json
import requests
from openai import OpenAI

# LLM configuration
LLM_BASE_URL = os.getenv("API_BASE_URL")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
HF_TOKEN = os.getenv("HF_TOKEN")

# Environment API configuration
ENV_BASE_URL = os.getenv(
    "ENV_BASE_URL",
    "https://suwanag-openenv-task-scheduler.hf.space"
)

client = OpenAI(
    api_key=HF_TOKEN,
    base_url=LLM_BASE_URL
)

MAX_STEPS = 50


def reset():
    response = requests.post(f"{ENV_BASE_URL}/reset")
    response.raise_for_status()
    return response.json()


def step(action):
    response = requests.post(f"{ENV_BASE_URL}/step", json={"action": action})
    response.raise_for_status()
    return response.json()


def fallback_action(observation):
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


def get_llm_action(observation):
    prompt = f"""
You are an intelligent task scheduling agent.

Current observation:
{json.dumps(observation, indent=2)}

Rules:
- If there are available tasks, prefer working on one.
- If no task is available, use "advance".
- Return ONLY valid JSON.
- Do not include markdown fences.

Valid format:
{{"action_type": "work", "task_id": "task_1", "effort": 1}}

Or:
{{"action_type": "advance", "task_id": null, "effort": 1}}
"""

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )

        text = response.choices[0].message.content.strip()
        action = json.loads(text)

        if "action_type" not in action:
            return fallback_action(observation)

        if action["action_type"] == "work" and not action.get("task_id"):
            return fallback_action(observation)

        if "effort" not in action:
            action["effort"] = 1

        return action

    except Exception:
        return fallback_action(observation)


def run():
    result = reset()
    observation = result["observation"]
    done = result["done"]
    total_reward = result.get("reward", 0.0)
    steps = 0
    task_name = "task-scheduler"

    print(f"[START] task={task_name}", flush=True)

    while not done and steps < MAX_STEPS:
        action = get_llm_action(observation)
        result = step(action)

        observation = result["observation"]
        done = result["done"]
        reward = result.get("reward", 0.0)
        total_reward += reward
        steps += 1

        print(
            f"[STEP] step={steps} reward={reward} done={done}",
            flush=True
        )

    final_score = observation.get("score", 0.0)

    print(
        f"[END] task={task_name} score={final_score} steps={steps} total_reward={round(total_reward, 4)}",
        flush=True
    )


if __name__ == "__main__":
    run()