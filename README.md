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
- Provides a FastAPI backend for uploading and processing sales files.
- Includes a React and TypeScript frontend for interacting with the application.

## Data Cleaning Rules

- **Dates:** Supports `YYYY-MM-DD`, `DD/MM/YYYY`, `Month DD YYYY`, and `YYYY/MM/DD` formats.
- **Date interpretation:** Dates using `DD/MM/YYYY` are interpreted as day/month/year. For example, `02/03/2026` means 2 March 2026.
- **Text fields:** Leading and trailing spaces are removed, and customer and product names are converted to title case.
- **Numeric fields:** Currency symbols, commas, and spaces are removed before converting quantity and unit price to numeric values.
- **Duplicates:** Exact duplicate rows are removed, keeping the first occurrence.
- **Missing values:** Records containing missing values are flagged in the cleaned dataset.
- **Sales calculation:** Total Sales is calculated by multiplying Quantity by Unit Price.
- **Excel security:** Formula-like text values are sanitized before being written to Excel reports.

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
├── frontend/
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

### 1. Clone the Repository

```bash
git clone https://github.com/Eyeru/sales-report-cleaner.git
cd sales-report-cleaner
```

### 2. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the FastAPI Backend

From the project root:

```bash
uvicorn app.api:app --reload
```

The API will run at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 4. Start the Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed in your terminal.

### 5. Run the Python Data Processing Pipeline (Optional)

From the project root:

```bash
python -c "from app.main import run_pipeline; run_pipeline(input_folder='sample_data', output_path='sample_output/report.xlsx')"
```
The generated Excel report will be saved in `sample_output/report.xlsx`.

### 6. Run Tests

From the project root:

```bash
pytest -v
```

## Technologies

### Backend and Data Processing

- Python
- Pandas
- OpenPyXL
- FastAPI
- Uvicorn

### Frontend

- React
- TypeScript
- Axios
- Vite

### Testing and Development

- Pytest
- HTTPX
- Python Logging
- Git and GitHub

## Project Status

The project includes a Python data-processing pipeline, formatted Excel report generation, logging, automated tests, a FastAPI backend, and a React frontend.

The backend test suite currently has 46 passing tests.

## Deployment Preparation

The application is prepared for deployment using Render.

### Backend — FastAPI

- **Service type:** Web Service
- **Root directory:** `.`
- **Runtime:** Python
- **Build command:** `pip install -r requirements.txt`
- **Start command:** `uvicorn app.api:app --host 0.0.0.0 --port $PORT`
- **Health check path:** `/health`

Environment variable:

| Variable | Value |
|---|---|
| `ALLOWED_ORIGINS` | Deployed frontend URL |

### Frontend — React + TypeScript + Vite

- **Service type:** Static Site
- **Root directory:** `frontend`
- **Build command:** `npm ci && npm run build`
- **Publish directory:** `dist`

Environment variable:

| Variable | Value |
|---|---|
| `VITE_API_URL` | Deployed backend URL |

### Runtime Versions

- Python 3.11.3
- Node.js 22.14.0

### Deployment Status

Deployment configuration and local verification are prepared. Actual hosting and deployment have not yet been performed.

### Verification

- Backend automated tests: 51 passing.
- Frontend production build: passing.
- Frontend ESLint: passing.
- Local upload, processing, and Excel download workflow: successful.

## Author

Built by Eyerusalem. I automate Excel and reporting workflows with Python. Available for freelance work on Upwork: https://www.upwork.com/freelancers/~019ec8a20351b23a09.

GitHub: [Eyeru](https://github.com/Eyeru)
