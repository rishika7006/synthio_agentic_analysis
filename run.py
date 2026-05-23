"""Entry point for the GAZYVA agentic analysis pipeline.

Usage:
    python run.py            # offline replay (no API key needed)
    ANTHROPIC_API_KEY=...  python run.py     # live Claude
    OPENAI_API_KEY=...     python run.py     # live GPT
"""
from agents.data_profiler import DataProfilerAgent
from agents.quant_analyst import QuantAnalystAgent
from agents.signal_extractor import SignalExtractionAgent
from agents.insight_synthesizer import InsightSynthesisAgent
from agents.report_composer import ReportComposerAgent
from llm.client import LLMClient
from orchestrator import Orchestrator


def main() -> None:
    llm = LLMClient()
    agents = [
        DataProfilerAgent(),
        QuantAnalystAgent(),
        SignalExtractionAgent(llm),
        InsightSynthesisAgent(llm),
        ReportComposerAgent(),
    ]
    Orchestrator(agents).run()


if __name__ == "__main__":
    main()
