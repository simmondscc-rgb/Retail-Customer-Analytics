# Retail Customer Analytics: Data Cleaning, Cohort Analysis & RFM Segmentation

## Project overview

This project demonstrates an end-to-end retail analytics workflow using a deliberately imperfect **synthetic e-commerce dataset** covering January–December 2025.

The dataset contains **2,000 customers** and **14,669 raw order lines**. Data-quality issues are intentionally injected so the workflow can demonstrate data auditing, cleaning, validation, SQL-based analysis and dashboard-ready output generation.

The pipeline produces cleaned customer and order tables, a row-level cleaning log, and CSV outputs for business analysis:

- Monthly delivered revenue and month-on-month change
- Category contribution to delivered revenue
- Return rate by category
- Customer cohort retention
- RFM customer scoring and segment summaries

> **Data disclaimer:** All records are synthetic. Results demonstrate analytical methods and should not be interpreted as actual retailer performance, customer behaviour or market trends.

## Business questions

1. How does delivered revenue change month by month?
2. Which product categories contribute most to delivered revenue?
3. Which categories have the highest return rates?
4. How do customer cohorts return in the months following their first recorded order?
5. How are customers distributed across recency/frequency-based RFM segments, and how much revenue does each segment contribute?

## Repository structure

```text
retail/
├── data/
│   ├── raw_orders.csv
│   ├── raw_customers.csv
│   ├── clean_orders.csv
│   └── clean_customers.csv
├── sql/
│   └── analysis.sql
├── outputs/
│   ├── monthly_revenue_mom.csv
│   ├── category_share.csv
│   ├── return_rate_by_category.csv
│   ├── cohort_retention.csv
│   ├── rfm_customers.csv
│   └── segment_summary.csv
├── generate_data.py
├── clean_data.py
├── analysis.py
├── cleaning_log.md
└── README.md
```

## Technology stack

- **Python:** pandas, CSV processing, data validation and cleaning
- **SQL:** SQLite, CTEs, aggregate functions, window functions (`LAG`, `RANK`, `NTILE`)
- **Analytics methods:** descriptive analysis, month-on-month analysis, cohort retention and RFM scoring
- **Outputs:** CSV files suitable for Power BI, Tableau or Excel dashboards

## How to run

Requirements: Python 3.9+ and pandas.

```bash
pip install pandas
python generate_data.py
python clean_data.py
python analysis.py
```

Run the commands from the `retail/` project directory.

### Pipeline stages

1. **Generate data — `generate_data.py`**
   - Creates 2,000 synthetic customer records and a raw order-line dataset.
   - Uses a fixed random seed (`7`) so the generated data is reproducible.
   - Injects duplicates, missing prices, price anomalies, inconsistent category labels, mixed date formats, invalid quantities and incomplete/inconsistent city labels.

2. **Clean data — `clean_data.py`**
   - Removes exact duplicate order lines.
   - Standardises category labels and parses mixed date formats into ISO format.
   - Removes rows with non-positive quantities.
   - Corrects extreme unit-price values using the product-level median when the value exceeds five times that product's median.
   - Imputes missing unit prices using the product-level median.
   - Standardises customer city labels and assigns `Unknown` to missing cities.
   - Calculates line revenue as `quantity × unit_price`.
   - Writes the number of affected rows for each logged cleaning step to `cleaning_log.md`.

3. **Analyse data — `analysis.py` and `sql/analysis.sql`**
   - Loads cleaned CSVs into an in-memory SQLite database.
   - Executes the named SQL queries and exports their results to `outputs/`.
   - Uses CTEs and window functions for monthly comparisons, ranking, cohort analysis and RFM scoring.

## Data-quality audit

The included `cleaning_log.md` records the following results for the supplied generated dataset:

| Cleaning step | Rows affected |
|---|---:|
| Raw order lines | 14,669 |
| Exact duplicate rows removed | 324 |
| Category labels standardised | 722 |
| Dates converted from DD/MM/YYYY to ISO | 433 |
| Invalid quantities removed (≤ 0) | 43 |
| Extreme prices corrected (> 5× product median) | 12 |
| Missing prices imputed (product median) | 142 |
| Missing customer cities set to `Unknown` | 80 |
| Clean order lines | 14,302 |

The cleaning log reports counts for the listed operations. These counts should not be added together to infer a unique number of affected records because a record can be involved in more than one cleaning operation.

## SQL analysis and outputs

| Output file | Analysis | Main fields / use |
|---|---|---|
| `monthly_revenue_mom.csv` | Monthly delivered revenue | Month, revenue, delivered orders, month-on-month percentage change |
| `category_share.csv` | Category contribution | Delivered revenue, revenue share and category rank |
| `return_rate_by_category.csv` | Category return analysis | Order-line count and return rate |
| `cohort_retention.csv` | Cohort retention | First-order cohort, month index, active customers and retention percentage |
| `rfm_customers.csv` | Customer-level RFM output | Recency days, purchase frequency, monetary value, R/F/M scores and assigned segment |
| `segment_summary.csv` | Segment profile | Customer count, revenue, customer share and revenue share |

### RFM approach

- **Recency:** days since the customer's latest delivered order, measured against 31 December 2025; scored into quartiles.
- **Frequency:** number of distinct delivered orders; grouped into fixed frequency bands.
- **Monetary:** total delivered revenue; scored into quartiles.
- **Segment labels:** the current SQL assigns the five labels using recency and frequency conditions. The monetary score is calculated and retained in the customer-level output, but it is **not currently used in the segment-label CASE expression**. This is an implementation choice to be aware of when interpreting or extending the model.

The fixed frequency bands avoid arbitrary NTILE splits when many customers have tied order counts.

## Findings from the supplied output files

These are descriptive findings from this synthetic dataset, not forecasts or claims about a real retailer.

1. **Category contribution:** Electronics generated approximately **38.66%** of delivered revenue, the largest share among the six categories. Home contributed 23.28%, while Sports contributed 19.34%.
2. **Return-rate variation:** Beauty had the highest return rate at **8.92%**, followed by Fashion at 8.38%. Books had the lowest rate at 7.57%.
3. **Customer value concentration:** The Champions segment represented **28.1% of customers** and contributed **56.7% of the revenue** represented in the RFM segment summary.
4. **At-risk segment:** At Risk / Lost customers represented **24.9% of customers** and contributed 7.1% of segment revenue. This can be used to demonstrate how segmentation supports prioritisation for further retention analysis.
5. **Monthly pattern:** Delivered revenue rose through most of the year and declined by **3.78% in December** compared with November. The generator deliberately increases customer sign-ups over the year, so this pattern must not be interpreted as organic market growth.

## Dashboard suggestions

Connect the CSVs in `outputs/` to Power BI, Tableau or Excel and create a dashboard with:

- KPI cards: delivered revenue, delivered orders, average order value (if calculated from the underlying order data), and customer count in the RFM output.
- Monthly delivered revenue trend with month-on-month change in a tooltip or secondary view.
- Category revenue share and category return-rate comparison.
- Cohort retention heatmap (`cohort` × `month_index`, coloured by `retention_pct`).
- RFM segment comparison using customer share and revenue share.
- Filters for month, category and segment where the data model supports them.

For a more complete dashboard, create a proper relationship between `clean_orders.csv` and `clean_customers.csv` using `customer_id`. Do not imply that the current exported SQL outputs already contain city-level analysis; that would require an additional query joining the customer table.

## Limitations and interpretation

- **Synthetic data:** the dataset is generated, not collected from a real retailer. It is useful for demonstrating a reproducible workflow, not for making real commercial recommendations.
- **Generator-driven growth:** customer sign-ups increase across the generated year. Monthly revenue growth therefore partly reflects the data-generation design and should not be presented as a real market trend.
- **Cleaning assumptions:** product-median imputation and the `>5× product median` outlier rule are simple, documented heuristics. They may not be appropriate for every product or business context.
- **Cohort definition:** cohorts are based on each customer's first recorded order month. The current cohort query counts activity across order statuses, whereas revenue and RFM calculations use delivered orders. Retention should therefore be interpreted according to that definition.
- **RFM implementation:** monetary scores are calculated, but the current segment-label rules use recency and frequency. A future iteration could explicitly incorporate all three dimensions.
- **No causal claims:** category return-rate differences and segment revenue concentration are descriptive. They do not establish why customers return products or why a segment spends more.

## Possible next steps

- Add unit tests for cleaning rules and SQL output checks.
- Compare alternative outlier and imputation methods.
- Extend cohort analysis to longer retention windows and clearly handle right-censored cohorts.
- Incorporate monetary score into RFM segment definitions and document the revised rules.
- Add customer-city analysis through a validated join.
- Build and publish an interactive dashboard, then add its verified link here.
- Validate the workflow on a real, appropriately licensed retail dataset before making claims about real-world customer behaviour.
