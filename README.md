# Meta Ads Analysis & Recommendation System

A rule-based data science project that takes raw Meta (Facebook/Instagram) ad data and turns it into **explainable recommendations**.

**Raw Data → Cleaning → Joining → Metrics → Exploration → Patterns → Recommendations → Evaluation**

No machine learning is used. The goal is to understand what the data says and explain the reasoning behind every recommendation.

---

## Questions This Project Answers

1. What is performing well and what isn't?
2. What patterns might explain performance?
3. Can those patterns become useful, explainable recommendations?

---

## Datasets

| File | Grain | Purpose |
|---|---|---|
| `meta_ads_synthetic_dataset.csv` | One ad on one day | Main performance data (spend, impressions, reach, clicks, leads) |
| `meta_ads_ad_metadata.csv` | One ad | Descriptive data (format, creative type, audience, headline) |

The two files are joined on `ad_id` (many performance rows → one metadata row).

---

## Project Structure

```text
project/
├── meta_ads_synthetic_dataset.csv
├── meta_ads_ad_metadata.csv
├── utils.py                 # shared helpers: chart theme, safe metrics, aggregation
├── step1_explore.py         # Stage 1: data understanding
├── step2_clean_join.py      # Stages 2-3: cleaning, joining, metrics
├── step3_eda_charts.py      # Stages 4-6: campaign / audience / ad / creative analysis
├── step4_time_anomaly.py    # Stages 7-8: time trends, fatigue, anomalies
├── rule_engine.py           # Stage 9: rule-based recommendations
├── step5_evaluate.py        # Evaluation: time-split test of the rules
├── requirements.txt
└── outputs/                 # created automatically
    ├── clean_joined.csv
    ├── quarantined_rows.csv
    ├── anomalies.csv
    ├── recommendations.csv
    └── *.png                # charts
```

---

## Setup

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

`requirements.txt`:

```text
pandas
numpy
matplotlib
```

---

## How to Run

Run the scripts **in this order**, since each step uses the previous step's output:

```bash
python step1_explore.py
python step2_clean_join.py
python step3_eda_charts.py
python step4_time_anomaly.py
python rule_engine.py
python step5_evaluate.py
```

---

## What Each Step Does

### Step 1: Explore
Prints shapes, dtypes, missing values, duplicates, date range, number of campaigns / ad sets / ads, suspicious values (negatives, zeros, clicks > impressions), and checks that every `ad_id` in the performance data exists in the metadata.

### Step 2: Clean, Join, Calculate Metrics
- Fixes data types and strips whitespace
- Removes exact duplicates and duplicate (date, ad_id) rows
- Sets negative values to NaN (impossible values)
- **Flags** logically odd rows instead of silently deleting them
- Moves unusable rows to `outputs/quarantined_rows.csv` so nothing disappears unseen
- Keeps zero-lead and zero-click days, because they are real outcomes, not errors
- Joins metadata with a validated many-to-one merge
- Calculates metrics with safe division

### Step 3: Exploratory Analysis
Compares campaigns, ad sets, audiences, individual ads, creative types, formats and headline features. Includes a bootstrap confidence interval on audience CPL to check whether differences are meaningful or just noise.

### Step 4: Time & Anomalies
- Weekly trends for CTR, frequency, CPL, spend and leads
- Per-ad creative-fatigue detection (first third vs last third of an ad's life)
- Anomaly detection using a robust z-score (median + MAD) per ad

### Step 5: Recommendations and Evaluation
See the sections below.

---

## Metrics

| Metric | Formula |
|---|---|
| CTR | clicks / impressions × 100 |
| CPC | spend / clicks |
| CPM | spend / impressions × 1000 |
| CPL | spend / leads |
| Lead Conversion Rate | leads / clicks × 100 |
| Frequency | impressions / reach |

Ratios are always computed from **summed raw numbers**, never by averaging daily ratios, which avoids the "average of averages" mistake. Divisions by zero return NaN.

---

## Recommendation Rules

Each ad is compared against the other ads in **its own ad set**.

| Rule | Trigger (simplified) | Suggested Action |
|---|---|---|
| `POSSIBLE_CREATIVE_FATIGUE` | CTR ↓, frequency ↑ and CPL ↑ (each > 5%) | Refresh creative, cap frequency |
| `POTENTIAL_SCALING_CANDIDATE` | CPL ≤ 85% of ad set CPL, stable, no worsening trend | Raise budget gradually (~20%) |
| `HIGH_CLICKS_WEAK_CONVERSION` | CTR ≥ 110% of ad set, conversion ≤ 80% of ad set | Check landing page / message match |
| `CONSISTENT_UNDERPERFORMER` | CPL ≥ 125% of ad set CPL | Reduce spend or test a replacement |
| `INSUFFICIENT_DATA` | Too few days, leads or impressions | Wait before judging |

Every recommendation includes:
- **What happened**: the numbers
- **Why it matters**: the business impact
- **What to do**: a suggested action
- **Certainty**: whether it is observed or only a *possible* explanation
- **Confidence**: High / Medium / Low, based on days and leads

All thresholds live in one dictionary (`T`) in `rule_engine.py` and can be tuned.

---

## Evaluation

`step5_evaluate.py` runs a **time-split test**:

1. Rules are built on the first half of the dates
2. They are tested on the second half, which they have never seen
3. Checks performed:
   - Do scaling candidates stay cheaper than their ad set?
   - Do underperformers stay more expensive?
   - Do fatigue-flagged ads keep getting worse, compared with unflagged ads?

---

## Key Findings

> Fill this in after running the scripts. Suggested format:

- **Best / worst campaign by CPL:** …
- **Audience differences:** … (are the bootstrap intervals overlapping?)
- **Creative type pattern:** …
- **Fatigue signal:** … (account-level and number of ads flagged)
- **Biggest anomaly:** …
- **Evaluation result:** … (did the rules hold up on unseen data?)

---

## Charts

![Audience Performance](outputs/audience_performance.png)
![Campaign CPL](outputs/campaign_performance_cpl.png)
![Creative Type CPL](outputs/creative_type_performance.png)
![Creative Fatigue](outputs/creative_fatigue_weekly.png)

---

## Limitations

- **Correlation ≠ causation.** Creative type, audience and campaign overlap, so an ad may look good only because of where it ran.
- **Small samples** make CPL swing widely, so minimum-data thresholds are applied.
- **Regression to the mean:** top performers often drift back toward average.
- **Scaling changes the auction:** CPL usually rises when budget rises.
- **Seasonality and competition** can look like creative fatigue.
- **Lead quality is not measured.** A cheap lead may be a poor lead.
- **The data is synthetic**, so patterns may not exist in real accounts.

---

## Possible Next Steps

- Anomaly detection algorithms (Isolation Forest)
- Clustering similar ads
- Forecasting future CPL
- Confidence scores for recommendations
- Comparing ML recommendations with the rule-based ones
- Streamlit dashboard

---

## Tech Stack

Python · pandas · NumPy · Matplotlib
