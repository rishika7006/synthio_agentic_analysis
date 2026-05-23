"""Base class shared by every agent in the pipeline."""
from __future__ import annotations


class Agent:
    """A single specialized worker.

    Each agent declares a `name` and a human-readable `task`, reads/writes the
    shared `context` dict, and returns its primary output. The Orchestrator is
    responsible for sequencing agents and passing the context between them.
    """
    name: str = "agent"
    task: str = "task"

    def run(self, context: dict):  # pragma: no cover - interface
        raise NotImplementedError

    def log(self, message: str) -> None:
        print(f"     [{self.name}] {message}")
