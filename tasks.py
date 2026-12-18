"""Task definitions are maintained in config/tasks.yaml."""

from __future__ import annotations

from pathlib import Path

import yaml
from crewai import Task

CONFIG_PATH = Path(__file__).parent / "config" / "tasks.yaml"


def create_tasks(agents: dict) -> dict[str, Task]:
    """Create the three tasks and explicitly wire their required context."""
    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    research = Task(config=config["research_task"], agent=agents["researcher"])
    writing = Task(
        config=config["writing_task"], agent=agents["writer"], context=[research]
    )
    review = Task(
        config=config["review_task"],
        agent=agents["reviewer"],
        context=[research, writing],
    )
    return {"research_task": research, "writing_task": writing, "review_task": review}
