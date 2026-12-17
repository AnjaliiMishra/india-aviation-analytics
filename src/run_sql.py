"""
Run every query in sql/analysis.sql against the warehouse and print the answers.

Run from the project folder:  python src/run_sql.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("data/aviation.db")
QUERIES = Path("sql/analysis.sql")

pd.set_option("display.width", 140)
pd.set_option("display.max_rows", 60)


def split_queries(text):
    """Split the file on ';' and keep each query's '-- Qn.' title line."""
    for block in text.split(";"):
        lines = [l for l in block.strip().splitlines() if l.strip()]
        titles = [l for l in lines if l.startswith("-- Q")]
        sql = "\n".join(l for l in lines if not l.startswith("--"))
        if sql:
            yield (titles[0].lstrip("- ") if titles else "Query"), sql


def main():
    with sqlite3.connect(DB_PATH) as conn:
        for title, sql in split_queries(QUERIES.read_text()):
            print("\n" + "=" * 80)
            print(title)
            print("=" * 80)
            print(pd.read_sql(sql, conn).to_string(index=False))


if __name__ == "__main__":
    main()
