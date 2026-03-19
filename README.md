# Mini ETL Portfolio Project (Junior-friendly)

A small, beginner-friendly ETL project that demonstrates a full data pipeline:

1. Read CSV files
2. Clean and validate data with Python + pandas
3. Load data into a local SQLite database
4. Run analytical SQL queries
5. Save query results as CSV files
6. Generate a short Markdown summary report

This is a simple project suitable for interviewing and portfolio presentations.

## 📁 Project structure

```
project_etl/
├── data/
│   └── raw/
│       ├── customers.csv
│       ├── orders.csv
│       └── products.csv
├── outputs/
│   ├── query_results/
│   └── reports/
├── sql/
│   ├── analytics.sql
│   └── schema.sql
├── main.py
├── requirements.txt
└── README.md
```

## ▶️ How to run

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Run the pipeline:

```bash
python main.py
```

3. View the outputs:
- SQLite database: `outputs/etl.db`
- Query results: `outputs/query_results/` (CSV files)
- Summary report: `outputs/reports/summary.md`

## 🧠 Why SQLite?

SQLite is included with Python and requires no setup. It is perfect for small portfolio projects where the goal is to focus on the ETL workflow rather than database administration.

## ✅ What the project demonstrates

- CSV ingestion with pandas
- Simple data cleaning (strip spaces, drop duplicates, validate values)
- Derived metric calculation (revenue)
- Loading data into a SQL database
- Running SQL analytics queries
- Exporting result sets as CSV
- Generating a Markdown report
