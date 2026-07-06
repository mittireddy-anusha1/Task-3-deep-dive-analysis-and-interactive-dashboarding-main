# Olist E-Commerce Performance Dashboard \& Deep-Dive Analysis

**Live Dashboard:** https://datastudio.google.com/reporting/f01c255a-5ae8-4ba9-9b3c-d009d5a19db2

## Project Overview

This project analyzes the Brazilian Olist e-commerce marketplace dataset (\~100,000 orders, 2016–2018) to define core business health metrics and conduct a deep-dive cohort analysis on customer retention. The goal was to move beyond surface-level reporting and answer a real business question: **how well does Olist retain the customers it acquires, and what does that mean for long-term revenue?**

The dataset covers orders, customers, payments, products, reviews, and sellers across multiple Brazilian marketplaces, joined into a single master table for analysis.

## Core KPIs

Five KPIs were selected to give a well-rounded view of the business across revenue, operations, loyalty, and customer satisfaction.

|KPI|Formula|Value|Business Rationale|
|-|-|-|-|
|**Average Order Value (AOV)**|Total payment value ÷ number of unique orders|R$ 160.99|Indicates revenue generated per transaction; informs pricing and promotion strategy|
|**On-Time Delivery Rate**|% of orders delivered on or before the estimated delivery date|91.89%|Delivery delays are a leading driver of poor customer experience and churn in e-commerce|
|**Repeat Purchase Rate**|(Customers with more than 1 order) ÷ (total unique customers)|3.12%|Measures how much of the business depends on repeat buyers vs. one-time buyers|
|**Average Review Score**|Mean of all order review scores (1–5 scale)|4.09 / 5|Proxy for overall customer satisfaction with the purchase experience|
|**Non-Delivered Rate**|% of orders with a status other than "delivered" (cancelled, unavailable, etc.)|2.98%|Surfaces operational/fulfillment issues affecting revenue and trust|

## Deep-Dive: Cohort Retention Analysis

**Method:** Customers were grouped into monthly cohorts based on the date of their first purchase. For each cohort, the percentage of customers who placed another order in each subsequent month was calculated, producing a retention curve.

**Key Finding:** Retention falls off a cliff almost immediately after the first purchase.

|Months Since First Purchase|Avg. Retention %|
|-|-|
|Month 0 (first purchase)|100%|
|Month 1|5.22%|
|Month 2|0.31%|
|Month 3+|\~0.2–0.3%|

Only **3.12% of all customers (2,997 of 96,096)** ever placed a second order. The overwhelming majority — nearly 97% — purchase once and never return.

**Why this happens:** Olist operates as a multi-seller marketplace, similar to Etsy. Customers frequently interact with the individual seller's storefront rather than the "Olist" brand itself, which limits brand loyalty and repeat engagement. This is a structural characteristic of the platform model, not a data quality issue.

**Lifetime Value Comparison:**

* Average LTV across all customers: calculated from total spend
* Repeat customers generate substantially higher average lifetime value than one-time buyers, despite being a tiny fraction of the customer base — underscoring how valuable (and rare) retention is on this platform

**Business Implication:** Because nearly all retention opportunity is concentrated in the first month after purchase, the highest-leverage intervention is a **post-purchase engagement strategy targeted at month 1** (e.g., a follow-up email, discount code, or loyalty incentive timed to the delivery window) rather than longer-term loyalty programs, which this data suggests would have limited reach.

## Interactive Dashboard

Built in Looker Studio, the dashboard includes:

* Real-time KPI scorecards for all 5 core metrics
* Revenue breakdown by product category (bar chart)
* Revenue by customer state (geo map)
* Top customers ranked by lifetime value (table)
* Interactive filters by order month and customer state

**Live link:** https://datastudio.google.com/reporting/f01c255a-5ae8-4ba9-9b3c-d009d5a19db2

## Tools \& Methodology

* **Python (pandas, numpy):** data cleaning, joining 9 raw source tables into a single master dataset, KPI calculation, cohort retention modeling
* **Looker Studio:** interactive dashboard and visualization layer, connected live to Google Sheets
* **Dataset source:** [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle)

## Repository Contents

* `build\_analysis.py` — full analysis pipeline: data joining, KPI calculation, cohort retention modeling
* `master\_orders.csv` — joined order-level dataset (orders, customers, payments, items, reviews, categories)
* `kpi\_summary.csv` — the 5 core KPI values
* `cohort\_retention\_long.csv` — retention % by cohort month and months-since-first-purchase
* `customer\_ltv.csv` — per-customer order count and total spend
* `README.md` — this report

## Key Takeaway

Olist's business is currently a high-volume, low-retention model. The data shows the company is highly effective at completing transactions (low cancellation rate, strong on-time delivery, solid review scores) but is not converting first-time buyers into repeat customers. The single biggest opportunity uncovered in this analysis is a focused, time-sensitive retention campaign aimed at the narrow first-month window where nearly all repeat-purchase behavior happens.

Author:Mittireedy Anusha

