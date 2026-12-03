# =====================================================================
# FILE 7: step5_evaluate.py
# WHAT THIS FILE DOES (Stage 8 of deliverables - Evaluation): tests the rules
# honestly with a time split. Rules are built on the FIRST half of the dates,
# then checked on the SECOND half (data the rules have never seen):
#   - scaling candidates: do they still beat their ad set later?
#   - underperformers: do they still lose later?
#   - fatigue flags: does CPL keep worsening / CTR stay lower?
# Also lists situations where the rules can be wrong.
# =====================================================================
import numpy as np
import pandas as pd
from utils import *
from rule_engine import build_recommendations

df = load_clean()
cut = df["date"].min() + (df["date"].max() - df["date"].min()) / 2
train, test = df[df["date"] <= cut], df[df["date"] > cut]
print(f"train: {train.date.min().date()} -> {train.date.max().date()} | test: {test.date.min().date()} -> {test.date.max().date()}")

rec = build_recommendations(train)
ad_test = agg_metrics(test, ["adset_id", "ad_id"])
set_test = agg_metrics(test, "adset_id").set_index("adset_id")
ad_train = agg_metrics(train, ["adset_id", "ad_id"]).set_index("ad_id")
ad_test["set_cpl"] = ad_test["adset_id"].map(set_test["cpl"])
t = ad_test.set_index("ad_id")


def ids(rule):
    return [i for i in rec.loc[rec.rule == rule, "ad_id"] if i in t.index]


print("\n--- Scaling candidates ---")
s = ids("POTENTIAL_SCALING_CANDIDATE")
if s:
    hold = (t.loc[s, "cpl"] < t.loc[s, "set_cpl"]).mean()
    print(f"{len(s)} flagged | still cheaper than ad set in test period: {hold:.0%}")
    print(f"avg CPL ratio vs ad set (test): {(t.loc[s,'cpl']/t.loc[s,'set_cpl']).mean():.2f}  (<1 = good)")

print("\n--- Underperformers ---")
u = ids("CONSISTENT_UNDERPERFORMER")
if u:
    still = (t.loc[u, "cpl"] > t.loc[u, "set_cpl"]).mean()
    print(f"{len(u)} flagged | still more expensive than ad set in test period: {still:.0%}")
    print(f"avg CPL ratio vs ad set (test): {(t.loc[u,'cpl']/t.loc[u,'set_cpl']).mean():.2f}  (>1 = rule worked)")

print("\n--- Fatigue flags ---")
f = ids("POSSIBLE_CREATIVE_FATIGUE")
if f:
    cpl_up = (t.loc[f, "cpl"] > ad_train.loc[f, "cpl"]).mean()
    ctr_down = (t.loc[f, "ctr"] < ad_train.loc[f, "ctr"]).mean()
    print(f"{len(f)} flagged | CPL kept rising: {cpl_up:.0%} | CTR kept falling: {ctr_down:.0%}")

print("\n--- Baseline for comparison: ads NOT flagged ---")
nf = [i for i in t.index if i not in set(f)]
print(f"unflagged ads whose CPL rose train->test: {(t.loc[nf,'cpl'] > ad_train.loc[nf,'cpl']).mean():.0%}")
print("If flagged % is not clearly higher than this baseline, the fatigue rule adds little.")

print("""
WHEN THE RECOMMENDATIONS MIGHT BE WRONG
 - Small samples: a few leads swing CPL a lot (we require min days/leads/impressions).
 - Regression to the mean: a great-looking ad often drifts back to average.
 - Scaling changes the auction: CPL usually rises when budget rises.
 - Confounding: creative type, audience and campaign are mixed; an ad may look
   good only because it ran in a better audience or period.
 - Seasonality/events can mimic fatigue or anomalies.
 - Lead QUALITY is not in the data: a cheap lead may be a bad lead.
 - Synthetic data may contain patterns that real accounts do not.
""")