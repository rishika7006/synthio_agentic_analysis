"""Agent 1: load and profile the raw dataset."""
import pandas as pd

import config
from agents.base import Agent


class DataProfilerAgent(Agent):
    name = "DataProfilerAgent"
    task = "load the star schema and profile its scope"

    FILES = [
        "fact_rx", "fact_rep_activity", "fact_payor_mix", "fact_ln_metrics",
        "hcp_dim", "rep_dim", "territory_dim", "account_dim", "date_dim",
    ]

    def run(self, context: dict) -> dict:
        frames = {f: pd.read_csv(config.DATA_DIR / f"{f}.csv") for f in self.FILES}
        context["frames"] = frames
        scope = {
            "hcps": int(frames["hcp_dim"].hcp_id.nunique()),
            "reps": int(frames["rep_dim"].rep_id.nunique()),
            "territories": int(frames["territory_dim"].territory_id.nunique()),
            "accounts": int(frames["account_dim"].account_id.nunique()),
            "rx_rows": int(len(frames["fact_rx"])),
            "activity_rows": int(len(frames["fact_rep_activity"])),
            "notes": int(frames["fact_rep_activity"].notes.notna().sum()),
        }
        self.log(f"loaded {len(frames)} tables from {config.DATA_DIR}")
        self.log(f"scope: {scope['hcps']} HCPs, {scope['reps']} reps, "
                 f"{scope['accounts']} accounts, {scope['notes']} rep notes")
        return scope
