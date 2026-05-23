"""Agent 3 (LLM): turn each physician's notes into a structured next-best-action.

This is the prototype of Synthio's "Context Engine": for every focus physician
the agent gathers their real rep notes, then asks an LLM to return a structured
record (read / reveal / action). In replay mode it loads the cached model output
so the pipeline still completes without an API key.
"""
import json

import config
from agents.base import Agent
from llm.prompts import SIGNAL_SYSTEM, signal_user


class SignalExtractionAgent(Agent):
    name = "SignalExtractionAgent"
    task = "LLM: extract a per-physician next-best-action from the notes"

    def __init__(self, llm):
        self.llm = llm

    def run(self, context: dict) -> list:
        F = context["frames"]
        a = (F["fact_rep_activity"]
             .merge(F["hcp_dim"][["hcp_id", "full_name", "specialty"]], on="hcp_id", how="left")
             .merge(F["account_dim"][["account_id", "name"]], on="account_id", how="left"))

        import os
        if os.getenv("FOCUS_ALL") == "1":
            focus = [{"name": n, "account": None} for n in
                     sorted(a[a.notes.notna()].full_name.dropna().unique())]
        else:
            focus = config.FOCUS_HCPS

        records = []
        for item in focus:
            name, acct = item["name"], item.get("account")
            sub = a[(a.full_name == name) & a.notes.notna()]
            if acct:
                sub = sub[sub["name"] == acct]
            notes = sub.notes.tolist()
            specialty = sub.specialty.iloc[0] if len(sub) else ""
            account = acct or (sub["name"].mode().iloc[0] if len(sub) else "")
            self.log(f"gathered {len(notes)} notes for {name} ({specialty}, {account})")
            if self.llm.live:
                rec = self.llm.complete_json(SIGNAL_SYSTEM, signal_user(name, specialty, account, notes))
                rec.update({"hcp": name, "specialty": specialty, "account": account})
                records.append(rec)

        if not self.llm.live:
            records = json.loads((config.CACHE_DIR / "context_engine.json").read_text())["records"]
            self.log(f"replay: loaded {len(records)} cached LLM records from cache/context_engine.json")

        context["context_engine"] = records
        (config.OUT_DIR / "context_engine.json").write_text(json.dumps({"records": records}, indent=2))
        self.log(f"wrote {len(records)} physician records -> outputs/context_engine.json")
        return records
