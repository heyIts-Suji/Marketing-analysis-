# =====================================================================
# FILE 0: requirements.txt  (or run in terminal)
# pip install pandas numpy matplotlib
# Folder layout:
#   project/
#     meta_ads_synthetic_dataset.csv
#     meta_ads_ad_metadata.csv
#     utils.py  step1_explore.py  step2_clean_join.py  step3_eda_charts.py
#     step4_time_anomaly.py  rule_engine.py  step5_evaluate.py
# Run order: step1 -> step2 -> step3 -> step4 -> rule_engine -> step5
# =====================================================================


# =====================================================================
# FILE 1: utils.py
# LIBRARIES: pandas (tables), numpy (maths), matplotlib (charts).
# WHAT THIS FILE DOES: shared helpers used by every other file:
#   - chart theme that copies your screenshots (purple bars, cyan/navy lines,
#     left-aligned titles, light horizontal grid, legend centred at the bottom)
#   - safe metric calculation (CTR, CPC, CPM, CPL, CVR, frequency) with no
#     divide-by-zero errors
#   - weekly aggregation and a per-ad trend calculator
# =====================================================================
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PERF_FILE = "meta_ads_synthetic_dataset.csv"
META_FILE = "meta_ads_ad_metadata.csv"
OUT_DIR = "outputs"
CLEAN_FILE = os.path.join(OUT_DIR, "clean_joined.csv")
os.makedirs(OUT_DIR, exist_ok=True)

PURPLE, CYAN, NAVY = "#5248c4", "#0099cc", "#004c7f"


def set_style():
    plt.rcParams.update({
        "figure.figsize": (10, 5), "figure.dpi": 110, "savefig.dpi": 200,
        "font.family": "DejaVu Sans", "font.size": 11,
        "axes.titlesize": 16, "axes.titlelocation": "left",
        "axes.labelsize": 11, "axes.edgecolor": "black",
        "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
        "grid.color": "#e6e6e6", "grid.linewidth": 1,
        "legend.frameon": False,
    })


def bottom_legend(fig, handles, labels):
    """Legend centred under the chart, like the reference images."""
    fig.legend(handles, labels, loc="lower center", ncol=len(labels),
               frameon=False, bbox_to_anchor=(0.5, -0.02), fontsize=11)
    fig.subplots_adjust(bottom=0.2)


def save(fig, name):
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved ->", path)


def sdiv(a, b):
    """Safe division: returns NaN where denominator is 0 or missing."""
    b = b.replace(0, np.nan) if hasattr(b, "replace") else b
    return a / b


def add_metrics(d):
    d = d.copy()
    d["ctr"] = sdiv(d["clicks"], d["impressions"]) * 100        # %
    d["cpc"] = sdiv(d["spend"], d["clicks"])
    d["cpm"] = sdiv(d["spend"], d["impressions"]) * 1000
    d["cpl"] = sdiv(d["spend"], d["leads"])
    d["cvr"] = sdiv(d["leads"], d["clicks"]) * 100              # lead conv. rate %
    d["frequency"] = sdiv(d["impressions"], d["reach"])
    return d


def agg_metrics(df, by):
    """Sum raw numbers first, THEN compute ratios (avoids averaging averages)."""
    by = [by] if isinstance(by, str) else list(by)
    g = df.groupby(by, dropna=False).agg(
        spend=("spend", "sum"), impressions=("impressions", "sum"),
        reach=("reach", "sum"), clicks=("clicks", "sum"), leads=("leads", "sum"),
        days=("date", "nunique"), ads=("ad_id", "nunique")).reset_index()
    return add_metrics(g)


def weekly(df, by=None):
    d = df.copy()
    d["week"] = d["date"].dt.to_period("W").dt.start_time
    keys = ["week"] + ([] if by is None else ([by] if isinstance(by, str) else list(by)))
    return agg_metrics(d, keys).sort_values(keys)


def load_clean():
    return pd.read_csv(CLEAN_FILE, parse_dates=["date"])


def ad_trend(df, min_weeks=4):
    """Compare the first third of an ad's life with the last third."""
    rows = []
    for (adset, ad), g in df.groupby(["adset_id", "ad_id"]):
        w = weekly(g)
        w = w[w["impressions"] > 0]
        if len(w) < min_weeks:
            continue
        k = max(1, len(w) // 3)
        first, last = w.head(k), w.tail(k)

        def chg(col):
            a, b = first[col].mean(), last[col].mean()
            return (b - a) / a if (pd.notna(a) and a != 0 and pd.notna(b)) else np.nan

        rows.append(dict(adset_id=adset, ad_id=ad, weeks=len(w),
                         ctr_change=chg("ctr"), freq_change=chg("frequency"),
                         cpl_change=chg("cpl"), spend_change=chg("spend"),
                         leads_change=chg("leads")))
    return pd.DataFrame(rows)


