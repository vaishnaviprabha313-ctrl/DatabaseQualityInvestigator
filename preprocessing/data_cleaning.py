
import pandas as pd
from pathlib import Path
from sqlalchemy import text

from db_connection import get_database_engine


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def load_audit_logs():
    """Load audit logs from MySQL database."""

    engine = get_database_engine()

    query = text("""
        SELECT
            id,
            username,
            ip_address,
            user_agent,
            action,
            table_name,
            record_id,
            event_time,
            details,
	     record_source
        FROM audit_logs
        ORDER BY id
    """)

    with engine.connect() as connection:
        df = pd.read_sql_query(query, connection)

    print("Audit logs loaded:", len(df))
    return df


def clean_audit_logs(df):
    """Clean and normalize audit log data."""

    df = df.copy()

    # Remove duplicate event IDs
    df = df.drop_duplicates(subset=["id"])

    # Normalize usernames
    df["username"] = (
        df["username"]
        .fillna("unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Normalize action names
    df["action"] = (
        df["action"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    # Clean IP addresses
    df["ip_address"] = (
        df["ip_address"]
        .fillna("unknown")
        .astype(str)
        .str.strip()
    )

    # Clean user agent information
    df["user_agent"] = (
        df["user_agent"]
        .fillna("unknown")
        .astype(str)
        .str.strip()
    )

    # Handle missing text values
    for column in ["table_name", "record_id", "details"]:
        df[column] = df[column].fillna("unknown")

    # Convert timestamps
    df["event_time"] = pd.to_datetime(
        df["event_time"],
        errors="coerce"
    )

    # Add useful behavioural features
    df["event_hour"] = df["event_time"].dt.hour

    df["event_day"] = df["event_time"].dt.day_of_week

    df["is_weekend"] = (
        df["event_day"].isin([5, 6])
    ).astype(int)

    print("Data cleaning completed!")
    print("Cleaned records:", len(df))
    print("Missing timestamps:", df["event_time"].isna().sum())

    return df


def save_processed_data(df):
    """Save cleaned data for machine learning."""

    output_file = PROCESSED_DIR / "cleaned_audit_logs.csv"

    df.to_csv(output_file, index=False)

    print("Processed data saved:", output_file)


def main():
    print("\nStarting audit log preprocessing...\n")


    try:
        raw_data = load_audit_logs()

        cleaned_data = clean_audit_logs(raw_data)

        save_processed_data(cleaned_data)

        print("\nPreprocessing completed successfully!")

    except Exception as error:
        print("\nPreprocessing failed!")
        print("Error:", error)


if __name__ == "__main__":
    main()
