# =====================================================================
# FILE 3: step2_clean_join.py
# WHAT THIS FILE DOES (Stages 2-3): cleans types, removes exact duplicates,
# turns impossible values into flags (NOT silent deletion), quarantines rows
# that cannot be used, joins metadata on ad_id (many rows -> one ad),
# calculates CTR/CPC/CPM/CPL/CVR/frequency, and saves clean_joined.csv.
# Decisions are printed so you can explain them in your report.
# =====================================================================
import numpy as np
import pandas as pd
from utils import PERF_FILE, META_FILE, CLEAN_FILE, OUT_DIR, add_metrics
import os

perf = pd.read_csv(PERF_FILE)
meta = pd.read_csv(META_FILE)
perf.columns = perf.columns.str.strip().str.lower()
meta.columns = meta.columns.str.strip().str.lower()
log = {"raw_rows": len(perf)}

# --- types ---
perf["date"] = pd.to_datetime(perf["date"], errors="coerce")
num_cols = ["spend", "impressions", "reach", "clicks", "leads"]
for c in num_cols:
    perf[c] = pd.to_numeric(perf[c], errors="coerce")
txt_cols = ["campaign_id", "campaign_name", "objective", "adset_id", "adset_name",
            "audience", "ad_id", "ad_name", "format", "creative_type"]
for c in txt_cols:
    perf[c] = perf[c].astype("string").str.strip()
for c in meta.columns:
    if meta[c].dtype == object:
        meta[c] = meta[c].astype("string").str.strip()

# --- duplicates: exact first, then same ad on same day (keep first) ---
log["exact_duplicates_removed"] = int(perf.duplicated().sum())
perf = perf.drop_duplicates()
log["same_ad_same_day_removed"] = int(perf.duplicated(["date", "ad_id"]).sum())
perf = perf.drop_duplicates(["date", "ad_id"], keep="first")

# --- invalid values: negative numbers cannot be real -> set to NaN ---
for c in num_cols:
    neg = perf[c] < 0
    log[f"negative_{c}_set_nan"] = int(neg.sum())
    perf.loc[neg, c] = np.nan

# --- logical flags (kept for investigation, not deleted blindly) ---
perf["flag_clicks_gt_impr"] = perf["clicks"] > perf["impressions"]
perf["flag_reach_gt_impr"] = perf["reach"] > perf["impressions"]
perf["flag_leads_gt_clicks"] = perf["leads"] > perf["clicks"]
perf["flag_zero_impr"] = perf["impressions"] == 0
perf["flag_spend_no_impr"] = (perf["spend"] > 0) & (perf["impressions"] == 0)

# --- quarantine rows we cannot compute honestly on ---
bad = (perf[["date", "ad_id"] + num_cols].isna().any(axis=1)
       | perf["flag_clicks_gt_impr"] | perf["flag_reach_gt_impr"]
       | perf["flag_leads_gt_clicks"] | perf["flag_spend_no_impr"])
quarantine = perf[bad]
perf = perf[~bad].copy()
log["rows_quarantined"] = len(quarantine)
quarantine.to_csv(os.path.join(OUT_DIR, "quarantined_rows.csv"), index=False)

# NOTE: zero leads / zero clicks days are REAL (not errors). They stay in the
# data; CPL/CPC are NaN for those days but totals still count the spend.

# --- join metadata (validate: many performance rows -> one metadata row) ---
meta = meta.drop_duplicates("ad_id")
m = meta.rename(columns={c: c + "_meta" for c in meta.columns if c != "ad_id"})
df = perf.merge(m, on="ad_id", how="left", validate="many_to_one", indicator=True)
log["rows_without_metadata"] = int((df["_merge"] == "left_only").sum())
df = df.drop(columns="_merge")

for c in ["format", "creative_type", "audience", "ad_name", "campaign_id", "adset_id"]:
    mc = c + "_meta"
    if mc in df.columns:
        log[f"{c}_mismatch_with_metadata"] = int(
            (df[c].notna() & df[mc].notna() & (df[c] != df[mc])).sum())
        df[c] = df[c].fillna(df[mc])
        df = df.drop(columns=mc)
if "headline_meta" in df.columns:
    df = df.rename(columns={"headline_meta": "headline"})

for c in ["audience", "format", "creative_type"]:      # tidy category labels
    df[c] = df[c].str.strip().str.title()

df["campaign_label"] = df["campaign_id"] + " - " + df["campaign_name"]
df = add_metrics(df)
df.to_csv(CLEAN_FILE, index=False)

print("\nCLEANING LOG")
for k, v in log.items():
    print(f"  {k}: {v}")
print("final rows:", len(df), "| saved ->", CLEAN_FILE)