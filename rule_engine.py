# =====================================================================
# FILE 6: rule_engine.py
# WHAT THIS FILE DOES (Stage 9): the rule-based recommendation system.
# Each ad is compared with the OTHER ads in its own ad set. Every
# recommendation contains: what happened, why it matters, what to do,
# whether it is proven or only a possible explanation, and a confidence level.
# Thresholds are in one dict so you can tune them.
# =====================================================================
import numpy as np
import pandas as pd
from utils import *

T = dict(min_days=14, min_leads=30, min_impr=10_000,
         scale_cpl_ratio=0.85, bad_cpl_ratio=1.25, stable_cv=0.5,
         ctr_high=1.10, cvr_low=0.80, trend=0.05)


def confidence(days, leads):
    if days >= 30 and leads >= 100:
        return "High"
    if days >= T["min_days"] and leads >= T["min_leads"]:
        return "Medium"
    return "Low"


def build_recommendations(df):
    ad = agg_metrics(df, ["adset_id", "ad_id"])
    names = df.drop_duplicates("ad_id").set_index("ad_id")["ad_name"]
    ad["ad_name"] = ad["ad_id"].map(names)
    ads_ = agg_metrics(df, "adset_id").set_index("adset_id")
    ad["set_cpl"], ad["set_ctr"], ad["set_cvr"] = (
        ad["adset_id"].map(ads_["cpl"]), ad["adset_id"].map(ads_["ctr"]), ad["adset_id"].map(ads_["cvr"]))
    d = df.assign(cpl_daily=df["cpl"])
    cv = (d.groupby("ad_id")["cpl_daily"].agg(lambda s: s.std() / s.mean())
          .rename("cpl_daily_cv"))
    ad = ad.merge(cv, on="ad_id", how="left").merge(
        ad_trend(df)[["ad_id", "ctr_change", "freq_change", "cpl_change"]], on="ad_id", how="left")

    out = []
    for _, r in ad.iterrows():
        enough = (r.days >= T["min_days"] and r.leads >= T["min_leads"]
                  and r.impressions >= T["min_impr"])
        conf = confidence(r.days, r.leads)
        base = dict(ad_id=r.ad_id, ad_name=r.ad_name, adset_id=r.adset_id, confidence=conf)
        if not enough:
            out.append({**base, "rule": "INSUFFICIENT_DATA",
                        "what": f"Only {int(r.days)} days / {int(r.leads)} leads.",
                        "why": "Metrics on small samples are noisy.",
                        "action": "Let it keep running before judging.",
                        "certainty": "n/a"})
            continue

        # RULE 1: possible creative fatigue
        if (r.ctr_change < -T["trend"] and r.freq_change > T["trend"] and r.cpl_change > T["trend"]):
            out.append({**base, "rule": "POSSIBLE_CREATIVE_FATIGUE",
                        "what": f"CTR {r.ctr_change:+.0%}, frequency {r.freq_change:+.0%}, CPL {r.cpl_change:+.0%} (early vs recent weeks).",
                        "why": "Audience may be seeing the same creative too often, making leads more expensive.",
                        "action": "Test a fresh creative or widen the audience; cap frequency.",
                        "certainty": "Possible explanation only - seasonality or competition could also cause this."})

        # RULE 2: scaling candidate
        if (r.cpl <= T["scale_cpl_ratio"] * r.set_cpl and r.cpl_daily_cv <= T["stable_cv"]
                and not (r.cpl_change > T["trend"])):
            out.append({**base, "rule": "POTENTIAL_SCALING_CANDIDATE",
                        "what": f"CPL {r.cpl:.0f} vs ad set {r.set_cpl:.0f} ({r.cpl/r.set_cpl-1:+.0%}), stable day to day.",
                        "why": "Cheaper leads than siblings with enough data and no worsening trend.",
                        "action": "Raise budget gradually (~20%) and monitor CPL for a week.",
                        "certainty": "Observed in history; CPL often rises when budget is scaled."})

        # RULE 3: high clicks, weak conversion
        if r.ctr >= T["ctr_high"] * r.set_ctr and r.cvr <= T["cvr_low"] * r.set_cvr:
            out.append({**base, "rule": "HIGH_CLICKS_WEAK_CONVERSION",
                        "what": f"CTR {r.ctr:.2f}% (set {r.set_ctr:.2f}%) but lead conv. {r.cvr:.1f}% (set {r.set_cvr:.1f}%).",
                        "why": "Ad attracts clicks that do not turn into leads; spend is wasted after the click.",
                        "action": "Check message match with landing page / form; consider a more qualifying headline.",
                        "certainty": "Possible explanation: curiosity clicks or landing-page friction."})

        # RULE 4: consistent underperformer
        if r.cpl >= T["bad_cpl_ratio"] * r.set_cpl:
            out.append({**base, "rule": "CONSISTENT_UNDERPERFORMER",
                        "what": f"CPL {r.cpl:.0f} vs ad set {r.set_cpl:.0f} ({r.cpl/r.set_cpl-1:+.0%}) with CTR {r.ctr:.2f}% (set {r.set_ctr:.2f}%).",
                        "why": "Costs more per lead than siblings that target the same audience.",
                        "action": "Reduce spend or test a replacement creative.",
                        "certainty": "Based on this period only; check for fatigue or an anomaly first."})
    return pd.DataFrame(out)


if __name__ == "__main__":
    df = load_clean()
    rec = build_recommendations(df)
    rec.to_csv(f"{OUT_DIR}/recommendations.csv", index=False)
    pd.options.display.width = 250
    pd.options.display.max_colwidth = 90
    print(rec["rule"].value_counts())
    for rule, g in rec.groupby("rule"):
        print(f"\n===== {rule} =====")
        for _, r in g.head(3).iterrows():
            print(f"[{r.confidence}] {r.ad_name} ({r.ad_id})\n  WHAT: {r.what}\n  WHY : {r.why}\n  DO  : {r.action}\n  NOTE: {r.certainty}")

