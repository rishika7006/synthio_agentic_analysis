# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
pip install -r requirements.txt   # pandas, numpy (+ anthropic/openai for live mode)

python run.py                     # offline REPLAY mode — uses cache/, no API key
ANTHROPIC_API_KEY=sk-... python run.py   # LIVE — real Claude calls
OPENAI_API_KEY=sk-...    python run.py   # LIVE — real GPT calls

FOCUS_ALL=1 python run.py         # extract every physician (default: 4 focus HCPs in config.py)
ANTHROPIC_MODEL=claude-opus-4-7 python run.py   # override model

python docs/make_diagram.py       # regenerate docs/architecture.png
```

There is no test suite or linter — verification is by running `run.py` and inspecting `outputs/*.json`.

## Architecture

The pipeline is a fixed sequence of five agents driven by a single orchestrator. Understanding three things lets you work productively across files:

**1. Shared `context` dict is the only inter-agent channel.**
`orchestrator.py` builds an empty `context: dict`, calls each agent's `run(context)` in order, and stores the return value under `context[agent.name]`. Agents both read and mutate `context` directly — e.g. `DataProfilerAgent` writes `context["frames"]` (the 9 loaded DataFrames), `QuantAnalystAgent` writes `context["hcp_table"]` and `context["metrics"]`, the LLM agents write `context["context_engine"]` and `context["insights"]`, and `ReportComposerAgent` reads all of them to emit `outputs/analysis_report.json`. When adding a new agent, the contract is implicit: what keys it consumes and produces in `context`.

**2. LLM agents have a built-in offline replay mode.**
`llm/client.py` detects API keys at startup and sets `self.live = True/False`. The two LLM agents (`signal_extractor.py`, `insight_synthesizer.py`) branch on `self.llm.live`: live → call `llm.complete_json()` with prompts from `llm/prompts.py`; replay → load the bundled JSON from `cache/` (`context_engine.json`, `ai_insights.json`). This is intentional — it keeps the pipeline reproducible without keys and is what makes the demo runnable anywhere. **Do not break the replay path** when modifying these agents; the cache files are committed and must stay shape-compatible with what live mode would produce. Provider-agnostic JSON parsing (handling ```json fences, surrounding prose) lives in `_parse_json` in `llm/client.py`.

**3. `cache/` is committed inputs; `outputs/` is generated and gitignored.**
`cache/*.json` are pinned LLM outputs that replay mode reads. `outputs/*.json` are written every run by the agents (`metrics.json`, `context_engine.json`, `ai_insights.json`, `analysis_report.json`) and are in `.gitignore`. If you change a prompt or the cache schema, regenerate `cache/` from a live run and re-commit.

### Agent pipeline (run.py order)

| # | Agent | Reads from context | Writes to context | Writes to disk |
|---|-------|---------------------|-------------------|----------------|
| 1 | `DataProfilerAgent` | — | `frames` (9 DataFrames), `DataProfilerAgent` (scope) | — |
| 2 | `QuantAnalystAgent` | `frames` | `hcp_table`, `metrics` (incl. theme counts) | `outputs/metrics.json` |
| 3 | `SignalExtractionAgent` (LLM) | `frames` | `context_engine` (per-HCP read/reveal/action) | `outputs/context_engine.json` |
| 4 | `InsightSynthesisAgent` (LLM) | `context_engine`, `metrics.theme_counts` | `insights` | `outputs/ai_insights.json` |
| 5 | `ReportComposerAgent` | all above | — | `outputs/analysis_report.json` |

All agents extend `agents/base.py:Agent` and implement `run(context) -> output`. To add a new step: subclass `Agent`, set `name`/`task`, and insert it into the list in `run.py:main()`.

### Configuration (config.py)

- `DATA_DIR` is resolved by `find_data_dir()`, which probes several candidate locations (sibling/parent folders, plus `~/Documents/synthio_labs_prep/data`) and falls back to `./data`. This makes the project portable across the parent repo layout.
- `FOCUS_HCPS` is the hard-coded list of 4 physicians (with their account) that the deck is built around. `FOCUS_ALL=1` overrides this and extracts every physician at their most-active account.
- Model defaults: `claude-sonnet-4-5` and `gpt-4o`, overridable via env vars.

### Theme classifier (QuantAnalystAgent)

`THEMES` in `agents/quant_analyst.py` is a transparent keyword-regex classifier over the 3,278 rep notes (7 categories). Counts are exact and reproducible — by design these are *not* LLM-generated. If you change keywords, the deck's bar chart numbers will move.

## Honesty contract

The README explicitly distinguishes deterministic vs. LLM-derived outputs: theme volumes and quantitative metrics are exact; per-physician records and cross-cutting insights are LLM output (live or replayed from `cache/`). Dollar/ROI impact is intentionally not fabricated. Preserve this distinction in any new agent — don't blur synthesized text into the metrics output, and keep prompts in `llm/prompts.py` (not inlined in agents) so the LLM behavior stays auditable.
