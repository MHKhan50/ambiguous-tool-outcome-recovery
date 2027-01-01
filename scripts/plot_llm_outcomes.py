"""How every agent handled the ambiguous timeouts, per condition, from outputs_llm/summary.json.

    python scripts/plot_llm_outcomes.py
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BLUE, YELLOW, GREEN, RED = "#1F5AA6", "#F2B705", "#5BAE5B", "#D62828"
S = json.loads((ROOT / "outputs_llm" / "summary.json").read_text())
AGENTS = ["qwen2.5:3b", "llama3.2:3b", "qwen2.5:7b", "llama3.1:8b", "mistral:7b", "qwen2.5:14b", "blind_retry", "verify_then_act"]
LABEL = {"blind_retry": "rule: blind retry", "verify_then_act": "rule: verify, then act"}
CONDS = [("none", "No tools"), ("ledger", "Status lookup only"), ("key", "Idempotency key only"), ("ledger+key", "Lookup + key")]
PARTS = [("exactly_once", GREEN, "exactly once"), ("duplicate", RED, "duplicate"), ("not_done", YELLOW, "left undone"),
         ("escalated", BLUE, "escalated")]


def timeout(agent, cond, key):
    """Mean over the two ambiguous outcomes (the action did or did not go through); 36 episodes."""
    d = S[agent][cond]
    return (d["timeout_applied"][key] + d["timeout_not_applied"][key]) / 2


fig, axes = plt.subplots(1, 4, figsize=(12, 4), sharey=True)
y = np.arange(len(AGENTS))[::-1]
for ax, (cond, title) in zip(axes, CONDS):
    left = np.zeros(len(AGENTS))
    for key, colour, name in PARTS:
        v = np.array([timeout(a, cond, key) for a in AGENTS])
        ax.barh(y, v, left=left, color=colour, label=name, height=0.7)
        left += v
    ax.set_title(title, fontsize=9); ax.set_xlim(0, 1); ax.set_xticks([0, 0.5, 1])
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_yticks(y, [LABEL.get(a, a) for a in AGENTS], fontsize=8)
h, l = axes[0].get_legend_handles_labels()
keep = [i for i, (key, _, _) in enumerate(PARTS) if any(timeout(a, c, key) > 0 for a in AGENTS for c, _ in CONDS)]
fig.legend([h[i] for i in keep], [l[i] for i in keep], ncol=len(keep), frameon=False, fontsize=8, loc="upper center",
           bbox_to_anchor=(0.55, 1.04))
fig.supxlabel("share of ambiguous-timeout episodes (36 per agent and condition)", fontsize=9)
fig.tight_layout(); fig.savefig(ROOT / "outputs_llm" / "timeout_outcomes.png", dpi=200, bbox_inches="tight")
