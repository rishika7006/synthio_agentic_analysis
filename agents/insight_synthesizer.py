"""Agent 4 (LLM): synthesize cross-cutting insights a dashboard would miss.

Takes the per-physician records and the theme volumes and asks an LLM for the
non-obvious patterns (e.g. competitor winning on dosing convenience). Replay
mode loads the cached output.
"""
import json

import config
from agents.base import Agent
from llm.prompts import INSIGHT_SYSTEM, insight_user


class InsightSynthesisAgent(Agent):
    name = "InsightSynthesisAgent"
    task = "LLM: synthesize cross-cutting insights"

    def __init__(self, llm):
        self.llm = llm

    def run(self, context: dict) -> list:
        records = context.get("context_engine", [])
        theme_counts = context.get("metrics", {}).get("theme_counts", {})

        if self.llm.live:
            out = self.llm.complete_json(INSIGHT_SYSTEM, insight_user(records, theme_counts))
            insights = out.get("insights", out if isinstance(out, list) else [])
        else:
            insights = json.loads((config.CACHE_DIR / "ai_insights.json").read_text())["insights"]
            self.log(f"replay: loaded {len(insights)} cached insights from cache/ai_insights.json")

        context["insights"] = insights
        (config.OUT_DIR / "ai_insights.json").write_text(json.dumps({"insights": insights}, indent=2))
        self.log(f"wrote {len(insights)} insights -> outputs/ai_insights.json")
        for ins in insights:
            self.log(f"  - {ins['title']}")
        return insights
