# =====================================================================
# FILE 2: step1_explore.py
# WHAT THIS FILE DOES (Stage 1): prints shape, date range, number of
# campaigns / ad sets / ads, duplicates, missing values, odd values, and
# checks whether every ad_id in performance exists in metadata.
# =====================================================================
import pandas as pd
from utils import PERF_FILE, META_FILE

perf = pd.read_csv(PERF_FILE)
meta = pd.read_csv(META_FILE)

for name, d in [("PERFORMANCE", perf), ("METADATA", meta)]:
    print(f"\n===== {name} =====")
    print("shape:", d.shape)
    print(d.dtypes)
    print("\nhead:\n", d.head())
    print("\nmissing values:\n", d.isna().sum())
    print("\nexact duplicate rows:", d.duplicated().sum())
    print("\nsummary:\n", d.describe(include="all").T)

print("\n===== PERFORMANCE FACTS =====")
print("date range:", pd.to_datetime(perf["date"], errors="coerce").min(),
      "->", pd.to_datetime(perf["date"], errors="coerce").max())
print("campaigns:", perf["campaign_id"].nunique())
print("ad sets  :", perf["adset_id"].nunique())
print("ads      :", perf["ad_id"].nunique())
print("duplicate (date, ad_id) pairs:", perf.duplicated(["date", "ad_id"]).sum())

print("\n===== SUSPICIOUS VALUES =====")
num = ["spend", "impressions", "reach", "clicks", "leads"]
for c in num:
    s = pd.to_numeric(perf[c], errors="coerce")
    print(f"{c}: negatives={(s < 0).sum()}, zeros={(s == 0).sum()}, "
          f"non-numeric={(s.isna() & perf[c].notna()).sum()}")
print("clicks > impressions :", (perf["clicks"] > perf["impressions"]).sum())
print("reach  > impressions :", (perf["reach"] > perf["impressions"]).sum())
print("leads  > clicks      :", (perf["leads"] > perf["clicks"]).sum())

print("\n===== HOW THE TWO FILES RELATE =====")
p_ids, m_ids = set(perf["ad_id"]), set(meta["ad_id"])
print("ads in performance but NOT in metadata:", len(p_ids - m_ids))
print("ads in metadata but NOT in performance:", len(m_ids - p_ids))
print("duplicate ad_id in metadata:", meta["ad_id"].duplicated().sum())
