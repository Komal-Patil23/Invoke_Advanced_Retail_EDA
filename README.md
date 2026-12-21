# Advanced EDA – Kaggle Sample Superstore
Repository name: `Invoke_Advanced_Retail_EDA`

Source: [Kaggle Sample Superstore Dataset by Vivek468](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final). The uploaded archive's original CSV is included unchanged. It contains 9,994 records and 21 columns. An analysis-ready CSV adds parsed dates, effective unit price (Sales / Quantity), implied cost (Sales - Profit), profit margin and shipping days.

## Run
`pip install -r requirements.txt`
`python src/analysis.py`
Open `notebooks/superstore_eda.ipynb` with Jupyter.

## Analysis
Data-quality review, KPI analysis, monthly trends, category/subcategory and regional/state performance, discount-profit association, correlation, RFM customer metrics, and Welch's t-test comparing order-level Consumer vs Corporate profit.

## Important caveats
The source has no online/offline channel field. Ship Mode is shipping method, not sales channel. UnitPrice is an effective average derived from Sales/Quantity, Cost is implied as Sales-Profit. Correlation and discount association do not prove causation.

## Outputs
`outputs/` contains cleaned data, KPI/quality summary, monthly/category/region tables, RFM table and charts. Run the pipeline to generate them.

## Submission checklist
- [x] Kaggle dataset, source link and raw CSV
- [x] Analysis-ready data and transformation definitions
- [x] Python pipeline, notebook, charts and KPI summaries
- [x] README, methodology and demo script
- [ ] Push to GitHub and add repository URL
- [ ] Record and add your own 2–3 minute demo video
