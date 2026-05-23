"""Agent 5: assemble the final report from every upstream agent's output."""
import json

import config
from agents.base import Agent


class ReportComposerAgent(Agent):
    name = "ReportComposerAgent"
    task = "assemble the final analysis report"

    def run(self, context: dict) -> dict:
        report = {
            "scope": context.get("DataProfilerAgent"),
            "metrics": context.get("metrics"),
            "context_engine": context.get("context_engine"),
            "insights": context.get("insights"),
        }
        path = config.OUT_DIR / "analysis_report.json"
        path.write_text(json.dumps(report, indent=2, default=str))
        n_rec = len(report["context_engine"] or [])
        n_ins = len(report["insights"] or [])
        self.log(f"composed analysis_report.json: {n_rec} physician records, {n_ins} insights")
        return report
