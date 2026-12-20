# Sales Report Cleaner

A Python application that cleans sales data, generates business summaries, and exports professionally formatted Excel reports.

## The Problem

Messy sales spreadsheets can waste hours of manual work. Inconsistent dates, duplicate transactions, extra spaces, and missing values make sales reporting difficult and unreliable.

## What It Does

- Reads and combines multiple CSV and Excel files.
- Removes duplicate transactions.
- Standardizes date formats.
- Cleans customer and product names.
- Flags records containing missing values.
- Calculates total sales.
- Generates sales summaries by product, month, and customer.
- Exports formatted Excel reports with separate Clean Data and Summary worksheets.
- Logs application activities and errors.

## Before and After

### Before Cleaning
![Messy sales data](screenshots/before-cleaning.png)

### Cleaned Data
![Clean sales data](screenshots/clean-data.png)

### Sales Summary
![Sales summary](screenshots/sales-summary.png)

## Project Structure

```text
sales-report-cleaner/
├── app/
├── tests/
├── data/
├── sample_data/
│   └── messy_sales.csv
├── sample_output/
│   └── report.xlsx
├── screenshots/
│   ├── before-cleaning.png
│   ├── clean-data.png
│   └── sales-summary.png
├── requirements.txt
└── README.md
```

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/Eyeru/sales-report-cleaner.git
cd sales-report-cleaner
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
python -c "from app.main import run_pipeline; run_pipeline(input_folder='sample_data', output_path='sample_output/report.xlsx')"
```

The generated Excel report will be saved in `sample_output/report.xlsx`.

## Run Tests

```bash
pytest -v
```

## Technologies

- Python
- Pandas
- OpenPyXL
- Pytest
- Python Logging

## Project Status

Core data processing, Excel report generation, logging, and automated testing are implemented. FastAPI integration is planned.

## Author

Built by Eyerusalem. I automate Excel and reporting workflows with Python. Available for freelance work on Upwork: https://www.upwork.com/freelancers/~019ec8a20351b23a09.

GitHub: [Eyeru](https://github.com/Eyeru)
