"""
Revised Supplementary Figures S1-S4 for MJDRDYPU mjdrdypu_451_26 (author proof R5, AQ2).

The R1 supplementary figures did not match their captions (S1 pyramid inverted and
unlabelled; S2 not split by intervention; S3/S4 raw analysis codes; S4 had no
edge-width encoding). All four are regenerated here from the same 484 candidate
records that underlie Table 1 (results/tables/extracted_studies_master.csv), using
the display labels of the main article.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]                      # anti_ageing_review/
DATA = ROOT / "results" / "tables" / "extracted_studies_master.csv"
RANK = HERE.parents[1] / "tables" / "intervention_credibility_ranking.csv"
OUT = HERE / "supplementary_figures"
OUT.mkdir(exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "savefig.dpi": 300,
    "savefig.bbox": "tight", "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#888888", "axes.labelcolor": "#222222",
    "xtick.color": "#444444", "ytick.color": "#444444",
})
INK, MUTED, GRID = "#222222", "#666666", "#e6e6e6"

DISPLAY = {
    "exercise": "Exercise", "microbiome": "Microbiome", "rapamycin_mtor": "Rapamycin/mTOR",
    "senolytics": "Senolytics", "caloric_restriction": "Caloric restriction",
    "lifestyle_bundle": "Lifestyle bundle", "nad_sirtuin": "NAD+/sirtuin", "fasting": "Fasting",
    "supplements": "Dietary supplements", "metformin": "Metformin",
    "sleep_circadian": "Sleep/circadian", "controversial": "Plasma/telomerase",
    "reprogramming": "Reprogramming", "stem_cell": "Stem cell",
}
OUTCOME = {
    "healthspan_functional_ageing": "Healthspan/\nfunctional ageing",
    "hard_ageing_relevance": "Hard ageing\nrelevance",
    "biological_ageing_biomarker": "Biological-age\nbiomarker",
    "surrogate_or_indirect": "Surrogate/\nindirect",
}
MECH = {
    "nutrient_sensing": "Nutrient sensing", "cellular_senescence": "Cellular senescence",
    "inflammaging": "Inflammaging", "epigenetic_alterations": "Epigenetic regulation",
    "mitochondrial_function": "Mitochondrial function",
    "proteostasis_autophagy": "Autophagy/proteostasis", "stem_cell_effects": "Stem-cell biology",
    "microbiome_host": "Microbiome-host pathways", "sirtuin_nad": "NAD+/sirtuin axis",
    "dna_repair_genomic": "DNA repair/genomic stability",
}

d = pd.read_csv(DATA)
order = pd.read_csv(RANK).sort_values("credibility_score", ascending=False)["intervention_name"].tolist()
assert len(d) == 484, len(d)


def save(fig, stem):
    fig.savefig(OUT / f"{stem}.png")
    fig.savefig(OUT / f"{stem}.tif", pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)


# ---------------- Figure S1: evidence hierarchy by model system ----------------
rct = d.study_design.eq("RCT_or_clinical_trial")
tiers = [
    ("Human RCT / clinical trial", int(rct.sum()), "#08306b"),
    ("Human, other designs", int((d.species_model.eq("human") & ~rct).sum()), "#2171b5"),
    ("Animal", int((d.species_model.eq("animal") & ~rct).sum()), "#6baed6"),
    ("Cellular / in vitro", int((d.species_model.eq("cellular") & ~rct).sum()), "#9ecae1"),
    ("Model system not determinable\nfrom title/abstract metadata",
     int((d.species_model.eq("unclear") & ~rct).sum()), "#d9d9d9"),
]
assert sum(t[1] for t in tiers) == 484
fig, ax = plt.subplots(figsize=(7.5, 4.6))
mx = max(t[1] for t in tiers)
for i, (lab, n, col) in enumerate(tiers):
    y = len(tiers) - 1 - i
    ax.barh(y, n, left=-n / 2, height=0.78, color=col, edgecolor="white", linewidth=2)
    pct = 100 * n / 484
    ax.text(mx / 2 + 8, y, f"{n}  ({pct:.1f}%)", va="center", ha="left", color=INK, fontsize=10)
    ax.text(-mx / 2 - 8, y, lab, va="center", ha="right", color=INK, fontsize=10)
ax.set_xlim(-mx / 2 - 175, mx / 2 + 75)
ax.set_ylim(-0.6, len(tiers) - 0.4)
ax.axis("off")
ax.set_title("Evidence hierarchy of candidate records (n = 484)", color=INK, fontsize=12, pad=8)
ax.text(0, -0.95, "Human evidence (top) is the smallest tier; most records are cellular, animal,\n"
        "or could not be assigned a model system from metadata alone.",
        ha="center", va="top", color=MUTED, fontsize=8.5)
save(fig, "Supplementary_Figure_S1_evidence_hierarchy")

# ---------------- Figure S2: timeline by intervention domain -------------------
focus = ["exercise", "microbiome", "senolytics", "nad_sirtuin"]
cols = {"exercise": "#0072B2", "microbiome": "#E69F00", "senolytics": "#009E73",
        "nad_sirtuin": "#CC79A7", "other": "#bdbdbd"}
t = d.dropna(subset=["year"]).copy()
t["year"] = t.year.astype(int)
t["grp"] = np.where(t.intervention_name.isin(focus), t.intervention_name, "other")
t = t[t.year >= 2010]
g = t.groupby(["year", "grp"]).size().unstack(fill_value=0).reindex(range(2010, 2027), fill_value=0)
g = g.reindex(columns=focus + ["other"], fill_value=0)
fig, ax = plt.subplots(figsize=(8.2, 4.4))
bottom = np.zeros(len(g))
for c in g.columns:
    lab = "All other classes" if c == "other" else DISPLAY[c]
    ax.bar(g.index, g[c], bottom=bottom, width=0.72, color=cols[c], edgecolor="white",
           linewidth=1.2, label=lab)
    bottom += g[c].values
for x, tot in zip(g.index, bottom):
    if tot:
        ax.text(x, tot + 1, f"{int(tot)}", ha="center", va="bottom", fontsize=7.5, color=MUTED)
ax.set_xticks(g.index)
ax.set_xticklabels([str(y) for y in g.index], rotation=45, ha="right")
ax.set_ylabel("Candidate records (n)")
ax.set_xlabel("Publication year")
ax.yaxis.grid(True, color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper left", fontsize=9)
n_pre, n_missing = int((d.year < 2010).sum()), int(d.year.isna().sum())
ax.set_title(f"Publication timeline of candidate records, 2010–2026 (n = {int(bottom.sum())})",
             color=INK, fontsize=12)
ax.text(0, -0.22, f"Not shown: {n_pre} records published before 2010 and {n_missing} records "
        "without a publication year in the metadata. 2026 is a partial year (search date).",
        transform=ax.transAxes, fontsize=8, color=MUTED, va="top")
save(fig, "Supplementary_Figure_S2_evidence_timeline")

# ---------------- Figure S3: intervention x outcome heatmap --------------------
m = pd.crosstab(d.intervention_name, d.ageing_domain_category)
m = m.reindex(index=order, columns=list(OUTCOME), fill_value=0)
fig, ax = plt.subplots(figsize=(7.2, 6.6))
im = ax.imshow(m.values, cmap="Blues", aspect="auto", vmin=0)
for i in range(m.shape[0]):
    for j in range(m.shape[1]):
        v = m.values[i, j]
        ax.text(j, i, str(v), ha="center", va="center", fontsize=9,
                color="white" if v > m.values.max() * 0.55 else INK)
ax.set_xticks(range(m.shape[1]))
ax.set_xticklabels([OUTCOME[c] for c in m.columns], fontsize=9)
ax.xaxis.tick_top()
ax.set_yticks(range(m.shape[0]))
ax.set_yticklabels([f"{DISPLAY[r]}  (n={int(m.loc[r].sum())})" for r in m.index], fontsize=9)
ax.set_xticks(np.arange(-.5, m.shape[1]), minor=True)
ax.set_yticks(np.arange(-.5, m.shape[0]), minor=True)
ax.grid(which="minor", color="white", linewidth=2)
ax.tick_params(which="both", length=0)
for s in ax.spines.values():
    s.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
cb.set_label("Candidate records (n)")
cb.outline.set_visible(False)
ax.set_title("Intervention class by ageing-outcome category (n = 484)", color=INK,
             fontsize=12, pad=46)
save(fig, "Supplementary_Figure_S3_intervention_outcome_heatmap")

# ---------------- Figure S4: intervention-mechanism bipartite network ---------
rows = []
for _, r in d.iterrows():
    for mech in str(r.mechanism).split(";"):
        mech = mech.strip()
        if mech in MECH:
            rows.append((r.intervention_name, mech))
e = pd.DataFrame(rows, columns=["i", "m"]).value_counts().rename("n").reset_index()
n_unclear = int((d.mechanism.astype(str).str.strip() == "unclear").sum())
mech_order = (e.groupby("m").n.sum().sort_values(ascending=False).index.tolist())
ints = [i for i in order if i in set(e.i)]
yi = {k: 1 - idx / (len(ints) - 1) for idx, k in enumerate(ints)}
ym = {k: 1 - idx / (len(mech_order) - 1) for idx, k in enumerate(mech_order)}
fig, ax = plt.subplots(figsize=(8.4, 6.8))
nmax = e.n.max()
for _, r in e.sort_values("n").iterrows():
    w = 0.6 + 7.4 * r.n / nmax
    ax.plot([0, 1], [yi[r.i], ym[r.m]], color="#2171b5",
            alpha=0.25 + 0.6 * r.n / nmax, linewidth=w, solid_capstyle="round", zorder=1)
ti = e.groupby("i").n.sum()
tm = e.groupby("m").n.sum()
for k, y in yi.items():
    ax.scatter(0, y, s=60, color="#08306b", zorder=2, edgecolor="white", linewidth=2)
    ax.text(-0.03, y, f"{DISPLAY[k]} ({ti[k]})", ha="right", va="center", fontsize=9, color=INK)
for k, y in ym.items():
    ax.scatter(1, y, s=60, color="#6baed6", zorder=2, edgecolor="white", linewidth=2)
    ax.text(1.03, y, f"{MECH[k]} ({tm[k]})", ha="left", va="center", fontsize=9, color=INK)
ax.text(0, 1.07, "Intervention class", ha="center", fontsize=10, weight="bold", color=INK)
ax.text(1, 1.07, "Mechanistic domain", ha="center", fontsize=10, weight="bold", color=INK)
ax.set_xlim(-0.75, 1.75)
ax.set_ylim(-0.06, 1.12)
ax.axis("off")
ax.set_title("Intervention–mechanism map (record-level links)", color=INK, fontsize=12)
ax.text(0.5, -0.1, f"Edge width and shade proportional to the number of records linking the pair "
        f"(maximum {nmax}).\nNode labels give total links per node. {n_unclear} records with no "
        "identifiable mechanism are not shown.",
        ha="center", fontsize=8, color=MUTED)
save(fig, "Supplementary_Figure_S4_mechanism_network")

# numbers used in captions
print("S1 tiers:", [(t[0].split(chr(10))[0], t[1]) for t in tiers])
print("S2 plotted:", int(bottom.sum()), "pre2010:", n_pre, "missing:", n_missing)
print("S2 focus 2010-14 vs 2022-26:", {c: (int(g.loc[2010:2014, c].sum()), int(g.loc[2022:2026, c].sum())) for c in focus})
print("S4 links:", len(e), "records-mech pairs:", int(e.n.sum()), "unclear:", n_unclear,
      "mechs:", mech_order)
