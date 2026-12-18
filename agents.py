"""Agent configuration is maintained in config/agents.yaml."""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from crewai import Agent, LLM

CONFIG_PATH = Path(__file__).parent / "config" / "agents.yaml"


def create_agents() -> dict[str, Agent]:
    """Return the three configured agents backed by the local Ollama model."""
    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    model = os.getenv("OLLAMA_MODEL", "llama3.1")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    llm = LLM(model=f"ollama/{model}", base_url=base_url, temperature=0.2)
    return {
        name: Agent(config=agent_config, llm=llm, verbose=False, allow_delegation=False)
        for name, agent_config in config.items()
    }
