"""Render the pipeline architecture diagram (docs/architecture.png)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

NAVY, BLUE, TEAL, PURPLE, GREEN = "#1F3864", "#2E75B6", "#2CA6A4", "#6B4E9E", "#3F9B4E"
INK, LINE, GREY = "#0E1B3D", "#C9D2DE", "#55617A"

fig, ax = plt.subplots(figsize=(11, 4.6))
ax.axis("off"); ax.set_xlim(0, 11); ax.set_ylim(0, 4.6)

ax.add_patch(FancyBboxPatch((0.4, 3.55), 10.2, 0.62, boxstyle="round,pad=0.02,rounding_size=0.05", fc=INK, ec="none"))
ax.text(0.65, 3.86, "ORCHESTRATOR", color="white", fontsize=12, fontweight="bold", va="center")
ax.text(3.05, 3.86, "assigns tasks, passes shared context, logs every agent run", color="#CADCFC", fontsize=9.5, va="center")

agents = [
    ("1", "Data Profiler", "load + scope", BLUE, ""),
    ("2", "Quant Analyst", "metrics + themes", BLUE, ""),
    ("3", "Signal Extractor", "per-MD next action", TEAL, "LLM"),
    ("4", "Insight Synth", "cross-cutting", PURPLE, "LLM"),
    ("5", "Report Composer", "assemble report", GREEN, ""),
]
n, w, x0, y, h = 5, 1.85, 0.4, 1.45, 1.55
gap = (10.2 - n * w) / (n - 1)
for i, (num, name, task, col, tag) in enumerate(agents):
    x = x0 + i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06", fc="white", ec=LINE, lw=1.2))
    ax.add_patch(plt.Rectangle((x, y + h - 0.12), w, 0.12, fc=col, ec="none"))
    ax.add_patch(plt.Circle((x + 0.32, y + h - 0.52), 0.18, fc=col, ec="none"))
    ax.text(x + 0.32, y + h - 0.52, num, color="white", fontsize=11, fontweight="bold", ha="center", va="center")
    if tag:
        ax.text(x + w - 0.14, y + h - 0.46, tag, color=col, fontsize=8, fontweight="bold", ha="right", va="center")
    ax.text(x + 0.16, y + 0.6, name, color=NAVY, fontsize=10, fontweight="bold", va="center")
    ax.text(x + 0.16, y + 0.28, task, color=GREY, fontsize=8.5, va="center")
    ax.add_patch(FancyArrowPatch((x + w / 2, 3.55), (x + w / 2, y + h), arrowstyle="-", color=LINE, lw=1))

for i in range(n - 1):
    x1 = x0 + i * (w + gap) + w
    x2 = x0 + (i + 1) * (w + gap)
    ax.add_patch(FancyArrowPatch((x1, y + h / 2), (x2, y + h / 2), arrowstyle="-|>", mutation_scale=12, color="#9AA6B8", lw=1.4))

ax.text(0.4, 0.62, "GAZYVA agentic analysis pipeline", color=NAVY, fontsize=13, fontweight="bold")
ax.text(0.4, 0.26, "Python · pandas · Claude / GPT API · runs offline (cached) or live with an API key", color=GREY, fontsize=9)

plt.tight_layout()
out = Path(__file__).resolve().parent / "architecture.png"
fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
print("wrote", out)
