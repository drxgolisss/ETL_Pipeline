"""Simple ETL pipeline (CSV -> SQLite -> SQL analytics).

This script is intentionally kept small and easy to read for a junior-level
portfolio project.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pandas as pd

# --- PATHS --------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "outputs"
QUERY_DIR = OUTPUT_DIR / "query_results"
REPORT_DIR = OUTPUT_DIR / "reports"
SQL_DIR = ROOT / "sql"

CUSTOMERS_CSV = RAW_DIR / "customers.csv"
PRODUCTS_CSV = RAW_DIR / "products.csv"
ORDERS_CSV = RAW_DIR / "orders.csv"

DATABASE_PATH = OUTPUT_DIR / "etl.db"
SCHEMA_SQL = SQL_DIR / "schema.sql"
ANALYTICS_SQL = SQL_DIR / "analytics.sql"


def ensure_dirs() -> None:
    """Create output directories if they don't exist."""

    for folder in [OUTPUT_DIR, QUERY_DIR, REPORT_DIR]:
        os.makedirs(folder, exist_ok=True)


def read_csv_files() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Read raw CSV files into pandas DataFrames."""

    print("Reading customers.csv...")
    customers = pd.read_csv(
        CUSTOMERS_CSV,
        dtype={"customer_id": str, "customer_name": str, "city": str},
        parse_dates=["signup_date"],
    )

    print("Reading products.csv...")
    products = pd.read_csv(
        PRODUCTS_CSV,
        dtype={"product_id": str, "product_name": str, "category": str},
    )

    print("Reading orders.csv...")
    orders = pd.read_csv(
        ORDERS_CSV,
        dtype={
            "order_id": str,
            "customer_id": str,
            "product_id": str,
            "region": str,
        },
        parse_dates=["order_date"],
    )

    return customers, products, orders


def clean_customers(customers: pd.DataFrame) -> pd.DataFrame:
    """Clean the customers dataframe."""

    print("Cleaning customers data...")

    # Remove rows with missing required fields
    customers = customers.dropna(subset=["customer_id", "customer_name", "city", "signup_date"])

    # Remove duplicate customer IDs
    customers = customers.drop_duplicates(subset=["customer_id"])

    # Strip whitespace in string columns
    for col in ["customer_id", "customer_name", "city"]:
        customers[col] = customers[col].astype(str).str.strip()

    # Ensure signup_date is datetime
    customers["signup_date"] = pd.to_datetime(customers["signup_date"], errors="coerce")
    customers = customers.dropna(subset=["signup_date"])

    return customers


def clean_products(products: pd.DataFrame) -> pd.DataFrame:
    """Clean the products dataframe."""

    print("Cleaning products data...")

    products = products.dropna(subset=["product_id", "product_name", "category"])
    products = products.drop_duplicates(subset=["product_id"])

    for col in ["product_id", "product_name", "category"]:
        products[col] = products[col].astype(str).str.strip()

    return products


def clean_orders(
    orders: pd.DataFrame, customers: pd.DataFrame, products: pd.DataFrame
) -> pd.DataFrame:
    """Clean the orders dataframe and add derived columns."""

    print("Cleaning orders data...")

    required_columns = [
        "order_id",
        "customer_id",
        "product_id",
        "quantity",
        "price",
        "order_date",
        "region",
    ]

    orders = orders.dropna(subset=required_columns)
    orders = orders.drop_duplicates(subset=["order_id"])

    # Strip whitespace
    for col in ["order_id", "customer_id", "product_id", "region"]:
        orders[col] = orders[col].astype(str).str.strip()

    # Convert types
    orders["quantity"] = pd.to_numeric(orders["quantity"], errors="coerce")
    orders["price"] = pd.to_numeric(orders["price"], errors="coerce")
    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")

    # Drop rows that failed conversion
    orders = orders.dropna(subset=["quantity", "price", "order_date"])

    # Enforce positive values
    orders = orders[orders["quantity"] > 0]
    orders = orders[orders["price"] > 0]

    # Normalize region casing (e.g., 'west' -> 'West')
    orders["region"] = orders["region"].str.title()

    # Derive revenue
    orders["revenue"] = orders["quantity"] * orders["price"]

    # Referential integrity checks (optional but useful for quality)
    missing_customers = set(orders["customer_id"]) - set(customers["customer_id"])
    if missing_customers:
        raise ValueError(
            f"Orders reference unknown customer_id(s): {sorted(missing_customers)}"
        )

    missing_products = set(orders["product_id"]) - set(products["product_id"])
    if missing_products:
        raise ValueError(
            f"Orders reference unknown product_id(s): {sorted(missing_products)}"
        )

    return orders


def create_database(conn: sqlite3.Connection) -> None:
    """Create the SQLite schema using the provided SQL file."""

    print("Creating database schema...")

    with open(SCHEMA_SQL, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    conn.executescript(schema_sql)


def load_into_sqlite(
    conn: sqlite3.Connection,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    orders: pd.DataFrame,
) -> None:
    """Load cleaned DataFrames into SQLite tables."""

    print("Loading data into SQLite...")

    customers.to_sql("customers", conn, if_exists="replace", index=False)
    products.to_sql("products", conn, if_exists="replace", index=False)
    orders.to_sql("orders", conn, if_exists="replace", index=False)


def run_analytics_queries(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    """Run SQL queries from analytics.sql and save each result as CSV."""

    print("Running analytics queries...")

    with open(ANALYTICS_SQL, "r", encoding="utf-8") as f:
        sql_text = f.read()

    statements = [s.strip() for s in sql_text.split(";") if s.strip()]

    results: dict[str, pd.DataFrame] = {}

    for i, statement in enumerate(statements, start=1):
        print(f"Running analytics query {i}...")
        df = pd.read_sql_query(statement, conn)
        results[f"query_{i:02d}"] = df

        out_path = QUERY_DIR / f"query_{i:02d}.csv"
        df.to_csv(out_path, index=False)

    return results


def generate_report(results: dict[str, pd.DataFrame]) -> None:
    """Generate a simple Markdown report summarizing query results."""

    print("Generating summary report...")

    report_path = REPORT_DIR / "summary.md"

    lines = [
        "# ETL Pipeline Summary",
        "",
        "This report contains the results of the analytics queries run against the ETL database.",
        "",
    ]

    for name, df in results.items():
        lines.append(f"## {name}")
        lines.append("")
        lines.append(f"- Rows: **{len(df)}**")
        lines.append(f"- CSV: `{QUERY_DIR / (name + '.csv')}`")
        lines.append("")
        lines.append("### Sample rows")
        lines.append("")
        lines.append("```csv")
        lines.extend(df.head(5).to_csv(index=False).strip().splitlines())
        lines.append("```")
        lines.append("")

    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()

    customers, products, orders = read_csv_files()
    customers = clean_customers(customers)
    products = clean_products(products)
    orders = clean_orders(orders, customers, products)

    # Use sqlite3 (standard library) for storage
    with sqlite3.connect(DATABASE_PATH) as conn:
        create_database(conn)
        load_into_sqlite(conn, customers, products, orders)
        results = run_analytics_queries(conn)

    generate_report(results)

    print("Done. Outputs are in the outputs/ folder.")


if __name__ == "__main__":
    main()
