"""Agent 2: deterministic quantitative analysis (no LLM).

Computes the franchise, segmentation, rep-effort and theme-volume numbers that
appear in the deck. Theme volumes use a transparent keyword classifier so they
are fully reproducible; the LLM agents handle the qualitative depth.
"""
import json

import numpy as np

import config
from agents.base import Agent

THEMES = {
    "Cost & affordability": ["cost", "afford", "co-?pay", "price", "cfo", "budget", "health economics", "economic"],
    "Access, payer & formulary": ["payer", "payor", "coverage", "formulary", "prior auth", "reimburse", "access", "barrier"],
    "Physician advocacy": ["advocate", "recommend", "colleague", "testimonial", "co-present", "symposium", "publication", "champion", "refer"],
    "Clinical confidence": ["tolerab", "safety", "efficac", "outcomes", "exceeded", "better than", "transformed", "confidence", "go-to", "first-line", "smooth"],
    "Adoption momentum": ["new patient", "patient start", "initiat", "starter kit", "eligible patient", "pipeline", "expand use", "highest ever"],
    "Hesitation": ["think about it", "wait and see", "cautious", "evaluating", "no immediate", "no definitive", "monitor", "open to"],
    "Competitor activity": ["competitor", "shifted .* away", "switch", "wavering", "prefer .* dosing"],
}


class QuantAnalystAgent(Agent):
    name = "QuantAnalystAgent"
    task = "compute commercial metrics and theme volumes"

    def run(self, context: dict) -> dict:
        F = context["frames"]
        rx, act, hcp = F["fact_rx"].copy(), F["fact_rep_activity"], F["hcp_dim"]
        rx["month"] = rx.date_id.astype(str).str[:6]

        m = rx.groupby("month").agg(trx=("trx_cnt", "sum"), nbrx=("nbrx_cnt", "sum")).reset_index()
        h = (rx.groupby("hcp_id").agg(trx=("trx_cnt", "sum"), nbrx=("nbrx_cnt", "sum"))
               .reset_index().merge(hcp, on="hcp_id"))
        comp = act[act.status == "completed"].groupby("hcp_id").size().rename("acts")
        h = h.merge(comp, on="hcp_id", how="left").fillna({"acts": 0})

        notes = act[act.notes.notna()].copy()
        theme_counts = {
            t: int(notes.notes.str.contains("|".join(p), case=False, regex=True).sum())
            for t, p in THEMES.items()
        }

        metrics = {
            "total_trx": int(rx.trx_cnt.sum()),
            "total_nbrx": int(rx.nbrx_cnt.sum()),
            "nbrx_ratio_pct": round(100 * rx.nbrx_cnt.sum() / rx.trx_cnt.sum(), 1),
            "avg_monthly_nbrx": int(round(m.nbrx.mean())),
            "avg_monthly_net_trx": round(float(m.trx.diff().mean()), 1),
            "tier_mean_trx": {t: int(round(v)) for t, v in h.groupby("tier").trx.mean().items()},
            "trx_cv": round(float(h.trx.std() / h.trx.mean()), 2),
            "corr_activity_trx": round(float(np.corrcoef(h.acts, h.trx)[0, 1]), 2),
            "theme_counts": theme_counts,
        }
        context["hcp_table"] = h
        context["metrics"] = metrics
        (config.OUT_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))

        self.log(f"TRx={metrics['total_trx']:,}, NBRx={metrics['total_nbrx']:,}, "
                 f"net/mo={metrics['avg_monthly_net_trx']}")
        self.log(f"tiers (A/B/C)={list(metrics['tier_mean_trx'].values())} CV={metrics['trx_cv']}, "
                 f"corr(activity,TRx)={metrics['corr_activity_trx']}")
        return metrics
