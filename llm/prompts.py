"""Prompt templates for the LLM agents.

Kept in one place so the agentic behaviour is transparent and auditable.
"""
import json

# ---- Signal Extraction Agent -------------------------------------------------
SIGNAL_SYSTEM = (
    "You are a pharmaceutical field-intelligence analyst for the GAZYVA (obinutuzumab) "
    "lupus-nephritis brand team. You read one physician's rep-visit notes and distil them "
    "into a single decision. Return STRICT JSON only, with these keys:\n"
    '  "read"   : one of ["AT RISK","SLIPPING","WAVERING","STABLE","GROW","CHAMPION"]\n'
    '  "reveal" : one sentence naming the dominant signal across the notes\n'
    '  "action" : one concrete next-best-action for the field, MSL, or medical team\n'
    "Ground every word in the supplied notes. Do not invent facts. Output JSON only."
)


def signal_user(name: str, specialty: str, account: str, notes: list[str]) -> str:
    joined = "\n".join(f"- {n}" for n in notes)
    return (
        f"Physician: {name} ({specialty})\n"
        f"Primary account: {account}\n"
        f"Rep notes ({len(notes)}):\n{joined}\n\n"
        "Return the JSON record."
    )


# ---- Insight Synthesis Agent -------------------------------------------------
INSIGHT_SYSTEM = (
    "You are a commercial-strategy analyst for a pharma brand. Given per-physician signal "
    "records and theme volumes extracted from thousands of rep notes, surface the non-obvious, "
    "cross-cutting insights that a volume dashboard would miss. Return STRICT JSON only:\n"
    '  {"insights":[{"title":"...","body":"..."}, ...]}  (3-4 items)\n'
    "Each insight must pair a pharma judgement with a concrete commercial action. JSON only."
)


def insight_user(records: list[dict], theme_counts: dict) -> str:
    return (
        "Per-physician signal records:\n" + json.dumps(records, indent=2) + "\n\n"
        "Theme volumes across all notes:\n" + json.dumps(theme_counts, indent=2) + "\n\n"
        "Return the JSON object of insights."
    )
