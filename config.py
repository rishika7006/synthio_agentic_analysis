"""Central configuration for the GAZYVA agentic analysis pipeline."""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


def find_data_dir() -> Path:
    """Locate the provided data/ folder from a few likely locations."""
    candidates = [
        HERE / "data",
        HERE.parent / "data",
        HERE.parent.parent / "data",
        Path.home() / "Documents" / "synthio_labs_prep" / "data",
    ]
    for c in candidates:
        if c.is_dir():
            return c.resolve()
    return (HERE / "data").resolve()


DATA_DIR = find_data_dir()
OUT_DIR = HERE / "outputs"
CACHE_DIR = HERE / "cache"
OUT_DIR.mkdir(exist_ok=True)

# Model selection (overridable via environment variables)
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

# Physicians to deep-extract with the LLM, each tied to the account where their
# key signal was logged (matches the deck). Set FOCUS_ALL=1 in the environment to
# extract every physician at their most-active account instead (live mode).
FOCUS_HCPS = [
    {"name": "Dr Jamie Davis", "account": "Pacific Hospital"},     # at-risk
    {"name": "Dr Jamie Lee", "account": "Bay Hospital"},           # slipping
    {"name": "Dr Casey Miller", "account": "Bay Medical Center"},  # champion
    {"name": "Dr Blake Johnson", "account": "Pacific Clinic"},     # GROW target
]
