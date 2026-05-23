"""Multi-provider LLM client with an offline replay mode.

LIVE mode  : set ANTHROPIC_API_KEY (Claude) or OPENAI_API_KEY (GPT). The LLM
             agents then make real model calls.
REPLAY mode: no key present. LLM agents fall back to the bundled cached model
             outputs in cache/ so the full pipeline still runs end to end and
             deterministically reproduces the deck. This keeps the project
             demoable on any machine while remaining honest about what ran.
"""
from __future__ import annotations
import json
import os

import config


class LLMClient:
    def __init__(self) -> None:
        self.provider = "replay"
        self.live = False
        self.model = None
        self._client = None

        if os.getenv("ANTHROPIC_API_KEY"):
            try:
                import anthropic
                self._client = anthropic.Anthropic()
                self.provider, self.model, self.live = "anthropic", config.ANTHROPIC_MODEL, True
            except Exception as exc:  # pragma: no cover
                print(f"[llm] anthropic unavailable ({exc}); falling back to replay")
        elif os.getenv("OPENAI_API_KEY"):
            try:
                import openai
                self._client = openai.OpenAI()
                self.provider, self.model, self.live = "openai", config.OPENAI_MODEL, True
            except Exception as exc:  # pragma: no cover
                print(f"[llm] openai unavailable ({exc}); falling back to replay")

        if self.live:
            print(f"[llm] LIVE mode -> {self.provider} ({self.model})")
        else:
            print("[llm] REPLAY mode -> no API key, using cached model outputs in cache/")

    def complete_json(self, system: str, user: str, max_tokens: int = 1500) -> dict:
        """Call the model and return parsed JSON. Only valid in live mode."""
        if not self.live:
            raise RuntimeError("LLMClient is in replay mode; agents should load cached output")
        if self.provider == "anthropic":
            msg = self._client.messages.create(
                model=self.model, max_tokens=max_tokens, system=system,
                messages=[{"role": "user", "content": user}],
            )
            text = "".join(b.text for b in msg.content if getattr(b, "type", None) == "text")
        else:
            msg = self._client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                response_format={"type": "json_object"},
            )
            text = msg.choices[0].message.content
        return _parse_json(text)


def _parse_json(text: str) -> dict:
    """Tolerant JSON extraction (handles ```json fences and surrounding prose)."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text.strip("`")
        if text.endswith("```"):
            text = text[:-3]
    i, j = text.find("{"), text.rfind("}")
    if i != -1 and j != -1:
        text = text[i:j + 1]
    return json.loads(text)
