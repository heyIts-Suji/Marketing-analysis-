# =====================================================================
# FILE 4: step3_eda_charts.py
# WHAT THIS FILE DOES (Stages 4-6): campaign / ad set / audience / ad /
# creative / headline analysis, and draws the 3 "pretty" charts from your
# screenshots (campaign CPL, audience CPL+CTR, creative type CPL) with the
# same look. Also bootstraps a confidence interval for audience CPL so you
# can say whether differences are meaningful.
# =====================================================================
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from utils import *

set_style()
df = load_clean()
pd.options.display.float_format = "{:,.2f}".format
pd.options.display.width = 200

# ---------- tables ----------
camp = agg_metrics(df, ["campaign_id", "campaign_label"])
# stability: how much does weekly CPL bounce inside each campaign?
wk = weekly(df, "campaign_id")
stab = wk.groupby("campaign_id")["cpl"].agg(lambda s: s.std() / s.mean()).rename("cpl_weekly_cv")
camp = camp.merge(stab, on="campaign_id")
print("\nCAMPAIGNS\n", camp.sort_values("cpl").to_string(index=False))

adset = agg_metrics(df, ["adset_id", "adset_name", "audience"])
print("\nAD SETS (best 10 by CPL, min 30 leads)\n",
      adset[adset.leads >= 30].sort_values("cpl").head(10).to_string(index=False))

aud = agg_metrics(df, "audience")
print("\nAUDIENCES\n", aud.sort_values("cpl").to_string(index=False))

ads = agg_metrics(df, ["ad_id", "ad_name", "creative_type", "format", "audience"])
good = ads[(ads.leads >= 30)]
print("\nTOP 10 ADS BY CPL\n", good.sort_values("cpl").head(10).to_string(index=False))
print("\nWORST 10 ADS BY CPL\n", good.sort_values("cpl", ascending=False).head(10).to_string(index=False))
print("\nHIGH CTR BUT LOW CVR ADS\n",
      good[(good.ctr > good.ctr.quantile(.75)) & (good.cvr < good.cvr.quantile(.25))]
      .to_string(index=False))

cre = agg_metrics(df, "creative_type")
fmt = agg_metrics(df, "format")
print("\nCREATIVE TYPE\n", cre.sort_values("cpl").to_string(index=False))
print("\nFORMAT\n", fmt.sort_values("cpl").to_string(index=False))

if "headline" in df.columns:
    h = df.copy()
    hl = h["headline"].fillna("")
    h["headline_has_number"] = hl.str.contains(r"\d")
    h["headline_is_question"] = hl.str.contains(r"\?")
    h["headline_length"] = pd.cut(hl.str.len(), [0, 30, 50, 500],
                                  labels=["short", "medium", "long"])
    for col in ["headline_has_number", "headline_is_question", "headline_length"]:
        print(f"\nHEADLINE FEATURE: {col}\n", agg_metrics(h, col).to_string(index=False))

# ---------- bootstrap CI: are audience differences meaningful? ----------
rng = np.random.default_rng(42)
print("\nAUDIENCE CPL 95% BOOTSTRAP CI (resampling days)")
for a, g in df.groupby("audience"):
    vals = []
    for _ in range(500):
        s = g.sample(len(g), replace=True, random_state=int(rng.integers(1e9)))
        vals.append(s["spend"].sum() / max(s["leads"].sum(), 1))
    print(f"  {a:12s} CPL {g.spend.sum()/g.leads.sum():7.1f}  CI [{np.percentile(vals,2.5):.1f}, {np.percentile(vals,97.5):.1f}]")
print("  -> if two intervals overlap heavily, the difference may be noise.")

# ---------- CHART 1: Audience CPL (bars) + CTR (line) ----------
a = aud.sort_values("cpl")
fig, ax = plt.subplots()
x = np.arange(len(a))
ax.bar(x, a["cpl"], width=0.5, color=PURPLE)
ax.set_xticks(x); ax.set_xticklabels(a["audience"])
ax.set_ylabel("CPL (₹)"); ax.set_ylim(0, a["cpl"].max() * 1.17)
ax.set_title("Audience Performance - CPL & CTR")
ax2 = ax.twinx(); ax2.grid(False)
ax2.plot(x, a["ctr"], color=CYAN, marker="o", lw=2.5, ms=8)
ax2.set_ylabel("CTR (%)")
ax2.set_ylim(a["ctr"].min() - 0.03, a["ctr"].max() + 0.09)
bottom_legend(fig, [Patch(color=PURPLE), Line2D([0], [0], color=CYAN, marker="o", lw=2.5)],
              ["CPL (₹)", "CTR (%)"])
save(fig, "audience_performance.png")

# ---------- CHART 2: Campaign CPL horizontal bars ----------
c = camp.sort_values("cpl")       # lowest at bottom, highest on top
fig, ax = plt.subplots()
ax.barh(c["campaign_label"], c["cpl"], height=0.55, color=PURPLE)
ax.grid(axis="y", visible=False); ax.grid(axis="x", visible=True)
ax.set_xlabel("CPL (₹)"); ax.set_xlim(0, c["cpl"].max() * 1.06)
ax.set_title("Campaign Performance - Cost Per Lead (CPL)")
bottom_legend(fig, [Patch(color=PURPLE)], ["Cost Per Lead"])
save(fig, "campaign_performance_cpl.png")

# ---------- CHART 3: Creative type CPL ----------
cr = cre.sort_values("cpl")
fig, ax = plt.subplots()
ax.bar(cr["creative_type"], cr["cpl"], width=0.45, color=PURPLE)
ax.set_ylabel("CPL (₹)"); ax.set_ylim(0, cr["cpl"].max() * 1.5)
ax.set_title("Creative Type - CPL Comparison")
bottom_legend(fig, [Patch(color=PURPLE)], ["Cost Per Lead"])
save(fig, "creative_type_performance.png")

# Remember: association only. Creative types may differ in audience/campaign mix.
print("\nCheck confounding: creative type x audience share of spend")
print(pd.crosstab(df["creative_type"], df["audience"], values=df["spend"],
                  aggfunc="sum", normalize="index").round(2))
