---
title: OpenEnv Task Scheduler
emoji: 🤖
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---


# OpenEnv Task Scheduler

A real-world OpenEnv environment where an AI agent learns to schedule and complete workplace tasks under time constraints.

## Overview

This project implements a task scheduling environment using the standard OpenEnv API:

- `reset()`
- `step()`
- `state()`

The environment simulates a realistic productivity workflow where an agent must decide how to allocate effort across tasks with:

- durations
- priorities
- deadlines
- dependencies

The goal is to maximize total reward by completing important tasks efficiently and on time.

---

## Real-World Scenario

This environment models a workplace task management setting.

An AI agent acts like a scheduler or productivity assistant that must decide:

- which task to work on
- when to wait
- how to prioritize available work
- how to respect dependencies between tasks

This is a real-world decision-making problem, not a toy game.

---

## Difficulty Levels

The environment includes three task settings:

### Easy
- Basic scheduling
- Fewer tasks
- No dependencies

### Medium
- More tasks
- Stronger priority and deadline pressure

### Hard
- Task dependencies
- Sequential planning required
- More complex scheduling decisions

---

## Action Space

The action space is structured and includes:

- `action_type`: `"work"`, `"advance"`, or `"idle"`
- `task_id`: the task to work on, if applicable
- `effort`: integer effort amount

### Example action

```json
{
  "action_type": "work",
  "task_id": "task_1",
  "effort": 1
}
```

## Observation Space

Each environment step returns an observation containing:

- message  
- current_time  
- remaining_tasks  
- completed_tasks  
- available_task_ids  

The API response also includes:

- reward  
- done  

### Example observation

```json
{
  "observation": {
    "message": "Worked on task task_1.",
    "current_time": 1,
    "remaining_tasks": 3,
    "completed_tasks": 0,
    "available_task_ids": ["task_1", "task_2", "task_3"]
  },
  "reward": 0.5,
  "done": false
}
```

## Reward Function

The environment uses shaped rewards so the agent receives partial progress signals.

### Positive rewards

- Partial reward for making progress on a task  
- Bonus for completing a task  
- Extra reward for completing high-priority tasks  
- Extra reward for finishing before deadlines  
- Final bonus for completing all tasks  

### Negative rewards

- Penalty for idling  
- Penalty for invalid actions  
- Penalty for violating dependencies  
- Penalty for leaving tasks overdue  

This helps the agent learn gradually rather than only from terminal success.

---

## Episode Termination

An episode ends when:

- all tasks are completed, or  
- maximum time is reached  

---

## Project Structure

```text
openenv-task-scheduler/
│
├── server/
│   ├── app.py
│   ├── environment.py
│   ├── models.py
│
├── client/
│   └── client.py
│
├── tasks/
│   ├── easy.py
│   ├── medium.py
│   ├── hard.py
│
├── openenv.yaml
├── Dockerfile
├── requirements.txt
└── README.md

```
## Setup Instructions

### 1. Clone or open the project folder

Open the project in VS Code.

### 2. Install dependencies

```bash
pip install -r requirements.txt

```

### 3. Run the OpenEnv server

```bash
python -m uvicorn server.app:app

```
### 4. Open the API docs

```bash
http://127.0.0.1:8000/docs

```
### 5. Run the baseline agent

```bash
python client/client.py

```
## Baseline Agent

The baseline agent is implemented in:

client/client.py

It follows a simple greedy strategy:

if a task is available, work on the first available task
otherwise advance time

This provides a deterministic and reproducible baseline for evaluation.

## Docker Usage

Build the container:

```bash
docker build -t openenv-task-scheduler .

```
Run the container:

```bash

docker run -p 7860:7860 openenv-task-scheduler

```

Then open:

```text
http://127.0.0.1:7860/docs

```

## Hugging Face Spaces Deployment

This project is designed to be deployed as a Docker-based Hugging Face Space.

Main deployment files:

Dockerfile
requirements.txt
openenv.yaml


## 📊 Baseline Evaluation Results

The baseline agent was evaluated across all difficulty levels using a deterministic greedy policy.

### Results

| Difficulty | Steps | Total Reward | Final Score |
|------------|------|--------------|-------------|
| Easy       | 6    | 18.9         | 0.90        |
| Medium     | 8    | 21.7         | 0.775       |
| Hard       | 8    | 26.7         | 0.8171      |

### Average Score

```
0.8307
Average Score (Baseline): **0.8307**
```

### Interpretation

- The agent performs near-optimally in the easy setting.
- Performance drops in medium due to tighter constraints.
- In hard mode, the agent handles dependencies and priorities reasonably well.
- The normalized score ensures consistent evaluation across all difficulty levels.
