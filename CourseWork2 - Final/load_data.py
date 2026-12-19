"""
load_data.py - Week 10: fill the database. Safe to run again.

Run it:  python load_data.py
"""
import pandas as pd
from pathlib import Path
from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

DATA_FOLDER = Path(__file__).parent / "DATA"

# load a domain dataset into SQLite
def load_domain_data(conn, filename, table):
    """the function finds the csv file, checks if there is a sqlite table, loads csv if the table doesn't exist
    , and keeps the records if the table exists"""
    csv_file = DATA_FOLDER / filename
    # check if the table already exists
    existing = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = ? AND name = ?",
        ("table", table)).fetchone()

    if existing is None:
        df = pd.read_csv(csv_file)
        df.to_sql(table, conn, index=False)
        print(table, "loaded successfully.")
    else:
        print(table, "already exists.")

if __name__ == "__main__":
    conn = connect_database()
    create_user_table(conn)

    csv_file = DATA_FOLDER / "raw.csv"
    if csv_file.exists():
        load_csv(conn, csv_file)
        print(f"Loaded {count_records(conn)} rows into the records table.")
    else:
        print("DATA/raw.csv not found - run fetch_data.py first.")

    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    load_domain_data(conn, "uae_technology_education_synthetic.csv", "uae_development") # load uae development data
    load_domain_data(conn, "cybersecurity_incidents_synthetic.csv", "cybersecurity") # load cybersecurity incidents data
    conn.close()