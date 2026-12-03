# =====================================================================
# FILE 5: step4_time_anomaly.py
# WHAT THIS FILE DOES (Stages 7-8): weekly fatigue chart (CTR + frequency on
# the left axis, CPL on the right, same style as your screenshot), flags ads
# whose first-third vs last-third trend matches "possible creative fatigue",
# and finds anomalies using a robust z-score (median + MAD) per ad.
# =====================================================================
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from utils import *

set_style()
df = load_clean()
pd.options.display.width = 200

# ---------- CHART: fatigue indicators (account level, weekly) ----------
w = weekly(df)
w = w[w["impressions"] > 0]
fig, ax = plt.subplots()
x = np.arange(len(w))
ax.plot(x, w["ctr"], color=PURPLE, marker="o", lw=2.5, ms=7)
ax.plot(x, w["frequency"], color=CYAN, marker="D", lw=2.5, ms=7)
ax.set_xticks(x)
ax.set_xticklabels([f"{d:%b} {d.day}" for d in w["week"]])
ax.set_ylabel("CTR (%) / Frequency")
lo = min(w["ctr"].min(), w["frequency"].min()); hi = max(w["ctr"].max(), w["frequency"].max())
ax.set_ylim(lo - 0.04, hi + 0.04)
ax2 = ax.twinx(); ax2.grid(False)
ax2.plot(x, w["cpl"], color=NAVY, marker="s", lw=2.5, ms=7)
ax2.set_ylabel("CPL (₹)")
ax2.set_ylim(w["cpl"].min() - 2, w["cpl"].max() + 3)
ax.set_title("Creative Fatigue Indicators Over Time (Weekly)")
bottom_legend(fig,
              [Line2D([0], [0], color=PURPLE, marker="o", lw=2.5),
               Line2D([0], [0], color=CYAN, marker="D", lw=2.5),
               Line2D([0], [0], color=NAVY, marker="s", lw=2.5)],
              ["CTR (%)", "Frequency", "CPL (₹)"])
save(fig, "creative_fatigue_weekly.png")

# ---------- other time series: spend & leads weekly ----------
fig, ax = plt.subplots()
ax.bar(x, w["spend"], width=0.5, color=PURPLE)
ax.set_xticks(x); ax.set_xticklabels([f"{d:%b} {d.day}" for d in w["week"]])
ax.set_ylabel("Spend (₹)"); ax.set_title("Weekly Spend & Leads")
ax2 = ax.twinx(); ax2.grid(False)
ax2.plot(x, w["leads"], color=CYAN, marker="o", lw=2.5)
ax2.set_ylabel("Leads")
bottom_legend(fig, [Line2D([0], [0], color=PURPLE, lw=8), Line2D([0], [0], color=CYAN, marker="o", lw=2.5)],
              ["Spend (₹)", "Leads"])
save(fig, "weekly_spend_leads.png")

# ---------- fatigue candidates per ad ----------
tr = ad_trend(df)
fat = tr[(tr.ctr_change < -0.05) & (tr.freq_change > 0.05) & (tr.cpl_change > 0.05)]
print(f"\nPOSSIBLE FATIGUE: {len(fat)} of {len(tr)} ads show CTR down, frequency up, CPL up (>5% each)")
print(fat.sort_values("cpl_change", ascending=False).head(15).to_string(index=False))
print("Caution: this is a pattern consistent with fatigue, not proof "
      "(seasonality, budget changes, auction competition can look similar).")

# ---------- anomaly detection: robust z-score per ad ----------
def robust_z(s):
    med = s.median()
    mad = (s - med).abs().median()
    if mad and mad > 0:
        return 0.6745 * (s - med) / mad
    sd = s.std()
    return (s - med) / sd if sd and sd > 0 else pd.Series(0.0, index=s.index)

rows = []
for ad_id, g in df.groupby("ad_id"):
    if len(g) < 14:
        continue                       # not enough history to define "normal"
    g = g.sort_values("date").copy()
    for metric in ["spend", "leads", "ctr", "cpl"]:
        s = g[metric]
        z = robust_z(s.fillna(s.median()))
        hit = g[z.abs() > 3.5]
        for idx, r in hit.iterrows():
            rows.append(dict(ad_id=ad_id, ad_name=r["ad_name"], date=r["date"].date(),
                             metric=metric, value=round(r[metric], 2),
                             normal_median=round(s.median(), 2), z=round(z[idx], 1),
                             direction="spike" if z[idx] > 0 else "drop"))
an = pd.DataFrame(rows)
if len(an):
    an["abs_z"] = an["z"].abs()
    an = an.sort_values("abs_z", ascending=False)
    an.drop(columns="abs_z").to_csv(f"{OUT_DIR}/anomalies.csv", index=False)
    print(f"\nANOMALIES FOUND: {len(an)}  (|robust z| > 3.5; 'normal' = ad's own median)")
    print(an.head(20).drop(columns="abs_z").to_string(index=False))
    print("\nAnomalies by date (clusters hint at account-wide events, not single-ad issues):")
    print(an.groupby("date").size().sort_values(ascending=False).head(10))

    # chart the biggest spend/leads anomaly
    top = an[an.metric.isin(["spend", "leads"])].head(1)
    if len(top):
        t = top.iloc[0]
        g = df[df.ad_id == t.ad_id].sort_values("date")
        fig, ax = plt.subplots()
        ax.plot(g["date"], g[t.metric], color=PURPLE, lw=2)
        pt = g[g["date"].dt.date == t.date]
        ax.scatter(pt["date"], pt[t.metric], color=CYAN, s=90, zorder=3)
        ax.set_title(f"Anomaly: {t.ad_name} - daily {t.metric}")
        ax.set_ylabel(t.metric.title())
        bottom_legend(fig, [Line2D([0], [0], color=PURPLE, lw=2.5),
                            Line2D([0], [0], color=CYAN, marker="o", lw=0)],
                      ["Daily value", "Anomaly"])
        save(fig, "anomaly_example.png")
else:
    print("No anomalies at |z| > 3.5")

