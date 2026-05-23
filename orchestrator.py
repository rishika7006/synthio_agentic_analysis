"""Orchestrator: assigns tasks to specialized agents and runs them in order.

This is the heart of the "agentic" design. Each agent owns one task; the
orchestrator sequences them, carries a shared context between them, and logs
which agent did what (and how long it took). Swapping replay for live LLM calls
changes nothing here, which is the point of the abstraction.
"""
from __future__ import annotations
import time


class Orchestrator:
    def __init__(self, agents: list):
        self.agents = agents
        self.context: dict = {}

    def run(self) -> dict:
        n = len(self.agents)
        print("=" * 72)
        print("GAZYVA agentic analysis pipeline")
        print("=" * 72)
        for i, agent in enumerate(self.agents, 1):
            print(f"\n[orchestrator] task {i}/{n}  ->  {agent.name}: {agent.task}")
            t0 = time.time()
            output = agent.run(self.context)
            self.context[agent.name] = output
            print(f"[orchestrator] {agent.name} finished in {time.time() - t0:.2f}s")
        print("\n" + "=" * 72)
        print("pipeline complete -> see outputs/analysis_report.json")
        print("=" * 72)
        return self.context
