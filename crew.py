"""Crew orchestration for the Researcher, Writer, and Reviewer agents."""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from crewai import Agent, Crew, LLM, Process, Task

CONFIG_DIR = Path(__file__).parent / "config"


def _load_yaml(filename: str) -> dict:
    with (CONFIG_DIR / filename).open(encoding="utf-8") as config_file:
        return yaml.safe_load(config_file)


def build_crew() -> Crew:
    """Create the sequential workflow using a locally hosted Ollama model."""
    agents_config = _load_yaml("agents.yaml")
    tasks_config = _load_yaml("tasks.yaml")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model_name = os.getenv("OLLAMA_MODEL", "llama3.1")
    llm = LLM(model=f"ollama/{model_name}", base_url=base_url, temperature=0.2)

    researcher = Agent(
        config=agents_config["researcher"], llm=llm, verbose=False, allow_delegation=False
    )
    writer = Agent(config=agents_config["writer"], llm=llm, verbose=False, allow_delegation=False)
    reviewer = Agent(
        config=agents_config["reviewer"], llm=llm, verbose=False, allow_delegation=False
    )

    research_task = Task(config=tasks_config["research_task"], agent=researcher)
    writing_task = Task(
        config=tasks_config["writing_task"], agent=writer, context=[research_task]
    )
    review_task = Task(
        config=tasks_config["review_task"],
        agent=reviewer,
        context=[research_task, writing_task],
    )

    return Crew(
        agents=[researcher, writer, reviewer],
        tasks=[research_task, writing_task, review_task],
        process=Process.sequential,
        verbose=False,
        memory=False,
    )


def run_research_workflow(topic: str) -> str:
    """Run the full workflow and return the final reviewed report as Markdown."""
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
    result = build_crew().kickoff(inputs={"topic": topic.strip()})
    return str(result.raw).strip()
