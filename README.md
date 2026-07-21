# E-Commerce CSV Data Pipeline

This project builds an end-to-end Python data pipeline for messy e-commerce
orders data. The pipeline extracts raw CSV data, cleans and standardizes fields,
validates data quality, calculates business metrics, and generates reporting
outputs.

## Project Goals

- Ingest raw order data from a CSV file
- Clean inconsistent text, date, currency, and percentage values
- Standardize business dimensions such as country, region, category, status, and payment method
- Detect and export data quality issues
- Create analysis-ready order data
- Generate a Markdown summary report with key business metrics

## Tech Stack

- Python
- pandas
- Markdown reporting
- unittest
- GitHub Actions

## Project Structure

```text
csv-data-pipeline/
|-- .github/workflows/pipeline.yml
|-- .vscode/
|-- data/
|   |-- raw/online_orders_raw.csv
|   `-- processed/
|-- reports/summary_report.md
|-- src/pipeline.py
|-- tests/test_pipeline.py
|-- .gitignore
|-- README.md
`-- requirements.txt
```

## Dataset

The raw dataset is stored at:

```text
data/raw/online_orders_raw.csv
```

The dataset intentionally includes realistic data quality problems:

- Mixed date formats
- Missing dates
- Ship dates before order dates
- Duplicate rows
- Inconsistent capitalization
- Messy country values such as `USA`, `US`, `U.S.`, and `United States`
- Category typos such as `stationary` vs. `stationery`
- Currency strings such as `$24.99`
- Discount values such as `10%`, `0.05`, and invalid text values
- Invalid quantities such as `0`, negative numbers, and text
- Missing and invalid email addresses

## How to Run

From the project root:

```powershell
.\.venv\Scripts\Activate.ps1
python src\pipeline.py
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Outputs

Running the pipeline creates:

```text
data/processed/cleaned_orders.csv
data/processed/data_quality_issues.csv
reports/summary_report.md
```

## Run Tests

```powershell
python -m unittest discover -s tests -v
```

In VS Code, press `Ctrl+Shift+B` to run the pipeline or choose
`Tasks: Run Test Task` from the Command Palette to run the tests.

## Key Metrics Generated

- Raw rows loaded
- Clean analysis-ready rows
- Rows with data quality issues
- Duplicate rows removed
- Unique customers
- Unique products
- Net revenue
- Total order value
- Average order value
- Revenue by region
- Revenue by category
- Top products by revenue
- Orders by status

## Optional Databricks Extension

This project can be extended to Databricks by loading the raw CSV into DBFS or
cloud storage, applying the same cleaning rules with PySpark, writing processed
records to Delta tables, and scheduling the workflow as a Databricks job.
