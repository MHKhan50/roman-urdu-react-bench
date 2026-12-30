"""Two more figures from results/runs.jsonl: the four methods on Roman Urdu questions against English ReAct, and
the two error types that grow in Roman Urdu (wrong arithmetic operator, skipped lookup).

    python plot_extra.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
BLUE, YELLOW, GREEN, RED = "#1F5AA6", "#F2B705", "#5BAE5B", "#D62828"
d = pd.read_json(ROOT / "results" / "runs.jsonl", lines=True)
MODELS = ["qwen2.5:3b", "llama3.2:3b", "llama3.1:8b", "qwen2.5:7b"]


def wilson(k, n, z=1.96):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, c - h, c + h


# 1. methods on Roman Urdu (common spelling)
METHODS = [("direct", "direct (records in the prompt)", BLUE), ("react_en_shot", "ReAct, English example", RED),
           ("react_ru_shot", "ReAct, Roman Urdu example", YELLOW), ("translate_react", "translate, then ReAct", GREEN)]
fig, ax = plt.subplots(figsize=(8, 3.8))
x = np.arange(len(MODELS)); w = 0.2
for k, (m, name, c) in enumerate(METHODS):
    vals = []
    for mod in MODELS:
        s = d[(d.model == mod) & (d.form == "ru") & (d.method == m)].correct
        vals.append(wilson(s.sum(), len(s)))
    p = np.array([v[0] for v in vals]); lo = np.array([v[1] for v in vals]); hi = np.array([v[2] for v in vals])
    ax.bar(x + (k - 1.5) * w, p, w, color=c, label=name, yerr=[p - lo, hi - p], capsize=2, error_kw={"lw": 0.8})
en = [d[(d.model == mod) & (d.form == "en") & (d.method == "react_en_shot")].correct.mean() for mod in MODELS]
for i, v in enumerate(en):
    ax.plot([i - 0.42, i + 0.42], [v, v], color="black", lw=1.2, ls="--",
            label="English, ReAct (reference)" if i == 0 else None)
ax.set_xticks(x, MODELS, fontsize=8); ax.set_ylim(0, 1.05); ax.set_ylabel("accuracy (lenient)")
ax.set_title("Roman Urdu questions: which method closes the gap to English? (95% Wilson intervals, 96 items)",
             fontsize=9)
ax.legend(frameon=False, fontsize=7.5, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.1))
ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", alpha=0.3)
fig.tight_layout(); fig.savefig(ROOT / "results" / "fig_methods_roman_urdu.png", dpi=180, bbox_inches="tight")

# 2. errors that grow in Roman Urdu (ReAct with the English example)
r = d[d.method == "react_en_shot"]
FORMS = [("en", "English", BLUE), ("ru", "Roman Urdu, common spelling", YELLOW), ("ru_var", "Roman Urdu, chat spelling", RED)]
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
for ax, (col, title) in zip(axes, [("op_error", "Wrong arithmetic operator (e.g. minus for \"saal baad\")"),
                                   ("skipped_lookup", "Fewer lookups than the question needs")]):
    for k, (f, name, c) in enumerate(FORMS):
        v = [r[(r.model == mod) & (r.form == f)][col].mean() for mod in MODELS]
        ax.bar(x + (k - 1) * 0.26, v, 0.26, color=c, label=name)
    ax.set_xticks(x, MODELS, fontsize=8); ax.set_title(title, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False); ax.grid(axis="y", alpha=0.3)
axes[0].set_ylabel("share of questions"); axes[0].legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(ROOT / "results" / "fig_error_types.png", dpi=180)
