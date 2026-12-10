# Retail Customer Analytics: Cleaning, Cohorts and RFM Segmentation

Synthetic e-commerce data (2,000 customers, ~14.7k order lines, Jan-Dec 2025) with **deliberately injected data-quality problems**: duplicates, missing prices, price typos, inconsistent categories, mixed date formats, invalid quantities, missing/inconsistent cities. The pipeline cleans it, analyses it in SQL (CTEs, window functions) and exports CSVs for a dashboard.

> The data is simulated. State this on your resume. To upgrade the project, rerun `sql/analysis.sql` on a real dataset such as Olist (Kaggle).

## Run (Python 3.9+, `pip install pandas`)
1. `python generate_data.py`   -> data/raw_orders.csv, data/raw_customers.csv
2. `python clean_data.py`      -> data/clean_*.csv + cleaning_log.md (count of every fix)
3. `python analysis.py`        -> outputs/*.csv (one per query in sql/analysis.sql)

## Dashboard (Tableau Public or Power BI, free)
Connect to the files in `outputs/`. Build 4 views:
1. Line chart: `monthly_revenue_mom.csv` (revenue by month, tooltip with mom_pct)
2. Bar chart: `category_share.csv` (share_pct by category, y-axis from zero)
3. Heatmap: `cohort_retention.csv` (cohort x month_index, colour = retention_pct)
4. Bar chart: `segment_summary.csv` (customer_share_pct vs revenue_share_pct by segment)
Publish to Tableau Public (File > Save to Tableau Public) and paste the link in your README and resume.

## Methods
- Cleaning: de-duplication, label standardisation, date parsing, median-based outlier correction (>5x product median), median imputation, invalid-row removal. All logged.
- SQL: CTEs, LAG() for month-on-month change, RANK(), NTILE(), cohort retention via month index.
- RFM: recency (quartiles), frequency (fixed bands, avoids NTILE tie problems), monetary (quartiles) -> 5 segments.

## Limitations (write these in your own words in the repo)
- Simulated data; revenue growth reflects the generator's customer sign-up ramp, so do not read it as a market trend.
- Median imputation and the 5x outlier rule are simple, documented choices.
