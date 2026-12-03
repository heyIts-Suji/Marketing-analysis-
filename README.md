# Meta Ads Analysis & Recommendation System

## Project Overview

You are given two datasets containing information about Meta advertising campaigns.

The goal is to use data science to answer three main questions:

1. **What is performing well and what isn't?**
2. **What patterns can we find that might explain performance?**
3. **Can we use those patterns to make useful recommendations about what to do next?**

The project should focus on learning the process of going from:

**Raw Data → Cleaning → Analysis → Insights → Recommendations**

You do **not** need to build a machine-learning model for the first version.

---

# The Datasets

You have two CSV files.

## 1. `meta_ads_synthetic_dataset.csv`

This is the **performance dataset**.

Each row represents the performance of **one ad on one particular day**.

It contains information such as:

| Column | Meaning |
|---|---|
| `date` | Date of the performance |
| `campaign_id` | Campaign identifier |
| `campaign_name` | Campaign name |
| `objective` | Campaign objective |
| `adset_id` | Ad set identifier |
| `adset_name` | Ad set name |
| `audience` | Audience type |
| `ad_id` | Ad identifier |
| `ad_name` | Ad name |
| `format` | Ad format |
| `creative_type` | Type of creative |
| `spend` | Money spent |
| `impressions` | Number of times the ad was shown |
| `reach` | Number of unique people reached |
| `clicks` | Number of clicks |
| `leads` | Number of leads generated |

This should be your **main dataset**.

---

## 2. `meta_ads_ad_metadata.csv`

This is the **ad metadata dataset**.

Each row represents **one ad**, rather than one day's performance.

It contains information such as:

| Column | Meaning |
|---|---|
| `ad_id` | Ad identifier |
| `campaign_id` | Campaign identifier |
| `adset_id` | Ad set identifier |
| `ad_name` | Ad name |
| `format` | Ad format |
| `creative_type` | Type of creative |
| `audience` | Audience type |
| `headline` | Headline used by the ad |

This dataset gives you additional information about **what the ads are**, rather than how they performed on a particular day.

You should learn how to **join the two datasets using `ad_id`**.

You do not necessarily need to use the metadata dataset immediately. First understand the performance dataset, then use the metadata to investigate whether characteristics of an ad are related to its performance.

---

# Stage 1: Understand the Data

Before analysing anything, explore both datasets.

Find out:

- How many rows does each dataset have?
- How many campaigns are there?
- How many ad sets are there?
- How many unique ads are there?
- What dates are covered?
- Are there duplicate rows?
- Are there missing values?
- What does each column mean?
- Are there any unusual or suspicious values?

Also check how the two datasets are related.

For example:

> Does every `ad_id` in the performance dataset exist in the metadata dataset?

---

# Stage 2: Clean the Data

Prepare the data for analysis.

Think about:

- Missing values
- Duplicate rows
- Zero values
- Invalid values
- Unexpected values
- Data types

Don't automatically delete unusual or missing data.

First understand **why** it exists and decide how it should be handled.

Explain your decisions.

---

# Stage 3: Calculate Advertising Metrics

The performance dataset contains raw numbers.

Use these to calculate useful metrics.

For example:

```text
CTR = clicks / impressions

CPC = spend / clicks

CPM = (spend / impressions) × 1000

CPL = spend / leads

Lead Conversion Rate = leads / clicks
```

Be careful with divisions where the denominator is zero.

Also think about what each metric actually tells you.

For example:

> A low CPC means clicks are cheap.

It does **not** necessarily mean the advertising campaign is successful.

---

# Stage 4: Explore Campaign Performance

Start at the highest level:

**Campaign → Ad Set → Ad**

Compare campaigns using metrics such as:

- Spend
- Leads
- CTR
- CPC
- CPL
- Lead conversion rate

Try to identify:

- Strong campaigns
- Weak campaigns
- Campaigns generating lots of leads
- Campaigns generating cheap leads
- Campaigns with unstable performance

Do not simply declare one campaign "the best."

Think about **why** you consider it successful and which metrics support that conclusion.

---

# Stage 5: Analyse Ad Sets and Audiences

Go one level deeper and compare ad sets.

Investigate whether different audiences behave differently.

For example:

- Broad
- Interest
- Lookalike
- Retargeting

Questions you could investigate:

> Does one audience type consistently have a lower CPL?

> Do some audiences generate more clicks but fewer leads?

> Are the differences large enough to be meaningful?

Remember that correlation does not automatically mean causation.

If one audience performs better, you can say:

> "This audience performed better in this dataset."

You cannot automatically conclude:

> "This audience will always perform better."

---

# Stage 6: Analyse Individual Ads

Now look at individual ads.

Identify:

- Strong performers
- Weak performers
- High-CTR ads
- High-CPL ads
- Ads with strong conversion rates
- Ads with inconsistent performance

Then look at the **metadata dataset**.

Join it to the performance data using:

```text
ad_id
```

Now investigate whether characteristics such as:

- Creative type
- Format
- Audience
- Headline

appear to be associated with better performance.

For example:

> Do video ads have better CTR than image ads?

> Do testimonial creatives generate cheaper leads?

> Do certain types of headlines appear more often among high-performing ads?

These are questions to investigate, not assumptions to prove.

---

# Stage 7: Analyse Performance Over Time

This is one of the most important parts of the project.

Don't only look at the total performance of an ad over 90 days.

Look at how its performance changes over time.

For example:

```text
Day 1 → Day 30 → Day 60 → Day 90
```

Investigate:

- CTR over time
- CPC over time
- CPL over time
- Leads over time
- Spend over time
- Frequency over time

Look for patterns.

For example:

```text
CTR ↓
Frequency ↑
CPL ↑
```

over a long period could be a pattern consistent with **creative fatigue**.

You don't have to claim that creative fatigue is definitely happening.

Instead, explain what the data shows and what you think it might indicate.

---

# Stage 8: Find Unusual Performance

Try to identify **anomalies**.

An anomaly is something that is unusually different from the normal behaviour of an ad or campaign.

For example:

> An ad normally spends ₹600–₹800 per day but suddenly spends ₹2,000.

Or:

> An ad normally generates 10–15 leads per day but suddenly generates 1.

Start with simple statistical methods.

You do **not** need to build a complicated anomaly-detection model.

Explain:

- What you considered normal
- How you identified unusual observations
- Why the observation is interesting

---

# Stage 9: Build a Recommendation System

Now turn your analysis into recommendations.

For the first version, use a **rule-based approach**.

You do not need machine learning.

For example:

```text
IF CTR is decreasing
AND frequency is increasing
AND CPL is increasing

→ "Possible creative fatigue"
```

Another example:

```text
IF CPL is consistently below
the ad set average
AND the ad has enough data
AND performance is stable

→ "Potential scaling candidate"
```

Another:

```text
IF CTR is high
BUT lead conversion rate is low

→ "High click volume but weak conversion"
```

These are only examples.

You should create your own rules based on what you discover during your analysis.

---

# Every Recommendation Needs a Reason

Don't make the system output:

> "Pause this ad."

Instead, it should produce something like:

> "This ad has consistently higher CPL than other ads in the same ad set while generating a similar amount of traffic. Consider reducing spend or testing a replacement."

The recommendation should answer:

**What happened?**

**Why does it matter?**

**What could we do about it?**

Also make it clear when something is only a **possible explanation** rather than something proven by the data.

---

# What You Need to Build

The required deliverable is a **Python notebook and analysis report**.

You do **not** need to build a website or dashboard for the first version.

Your project should contain:

### 1. Data Exploration

Show that you understand both datasets and how they relate.

### 2. Data Cleaning

Explain how you handled missing, duplicate, invalid and unusual data.

### 3. Data Joining

Join the performance data with the metadata using `ad_id`.

Explain why the join is useful.

### 4. Metric Calculation

Calculate the relevant advertising metrics.

### 5. Exploratory Data Analysis

Use tables and visualisations to investigate:

- Campaign performance
- Ad set performance
- Audience performance
- Ad performance
- Creative performance
- Performance over time

### 6. Findings

Identify the most interesting patterns you discovered.

Don't just show charts.

Explain what they mean.

### 7. Recommendation Engine

Create a simple rule-based system that turns your findings into recommendations.

### 8. Evaluation

Test your recommendations against the data.

Ask:

> Do these rules actually identify the patterns I intended them to identify?

Also discuss situations where your recommendations might be wrong.

---

# Important Things to Remember

### Don't start with machine learning

First learn what the data is telling you.

A good analysis using statistics and visualisation is better than a complicated ML model that you don't understand.

### Don't optimise for one metric

An ad with a low CPC isn't necessarily good.

An ad with a high CTR isn't necessarily good.

An ad with lots of leads isn't necessarily efficient.

Always look at multiple metrics together.

### Don't confuse correlation with causation

If video ads have lower CPL, that doesn't prove that using video **causes** lower CPL.

It simply means that, in this dataset, you observed an association.

### Don't blindly remove unusual data

An unusual observation might be an error.

It might also be an important event.

Investigate it first.

### Explain your reasoning

The most important part of this project isn't producing numbers.

It's learning to explain:

**What happened → What might explain it → How confident are we → What should we do next?**

---

# Optional Advanced Work

Only after completing the core project, you can explore:

- Anomaly detection algorithms
- Clustering similar ads
- Predicting future performance
- Machine-learning models
- Feature importance
- Confidence scores for recommendations
- Comparing ML recommendations against rule-based recommendations
- Building a Streamlit dashboard

These are optional.

---

# The Main Question

At the end of the project, you should be able to answer:

> **Given historical advertising data, can we discover meaningful patterns in campaign performance and turn those patterns into explainable recommendations about what to do next?**

The goal isn't to build the most complicated model.

The goal is to learn the full data-science process:

**Raw Data → Cleaning → Joining → Exploration → Metrics → Analysis → Patterns → Recommendations → Evaluation**