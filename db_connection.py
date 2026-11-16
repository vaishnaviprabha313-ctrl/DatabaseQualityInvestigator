


import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL

# Load environment variables
load_dotenv()

# Select database mode
DB_MODE = os.getenv("DB_MODE", "local").lower()

if DB_MODE == "cloud":
    required_variables = [
        "TIDB_USER",
        "TIDB_HOST",
        "TIDB_PASSWORD",
        "TIDB_SSL_CA"
    ]

    for variable in required_variables:
        if not os.getenv(variable):
            raise ValueError(f"Missing {variable} in .env file")

    ca_path = Path(__file__).parent / os.getenv("TIDB_SSL_CA")

    if not ca_path.is_file():
        raise FileNotFoundError(f"TiDB CA certificate not found: {ca_path}")

    db_url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("TIDB_USER"),
        password=os.getenv("TIDB_PASSWORD"),
        host=os.getenv("TIDB_HOST"),
        port=int(os.getenv("TIDB_PORT", "4000")),
        database="database_quality_investigator"
    )

    engine = create_engine(
        db_url,
        connect_args={"ssl": {"ca": str(ca_path)}},
        pool_pre_ping=True,
        echo=False
    )

elif DB_MODE == "local":
    required_variables = ["DB_USER", "DB_HOST", "DB_NAME"]

    for variable in required_variables:
        if not os.getenv(variable):
            raise ValueError(f"Missing {variable} in .env file")

    db_url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME")
    )

    engine = create_engine(
        db_url,
        pool_pre_ping=True,
        echo=False
    )

else:
    raise ValueError("DB_MODE must be either 'local' or 'cloud'")


# Test database connection
def test_connection():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

            print("MySQL connection successful!")

            count = connection.execute(
                text("SELECT COUNT(*) FROM audit_logs")
            ).scalar_one()

            print("Total audit records:", count)
            print("Database is ready for investigation.")

    except Exception as error:
        print("Database operation failed!")
        print("Error:", error)


# Record cybersecurity events
def log_event(
    username,
    action,
    table_name=None,
    record_id=None,
    details=None,
    ip_address=None,
    user_agent=None
):
    try:
        query = text("""
            INSERT INTO audit_logs (
                username,
                ip_address,
                user_agent,
                action,
                table_name,
                record_id,
                event_time,
                details
            )
            VALUES (
                :username,
                :ip_address,
                :user_agent,
                :action,
                :table_name,
                :record_id,
                CURRENT_TIMESTAMP,
                :details
            )
        """)

        with engine.begin() as connection:
            result = connection.execute(
                query,
                {
                    "username": username,
                    "ip_address": ip_address,
                    "user_agent": user_agent,
                    "action": action.upper(),
                    "table_name": table_name,
                    "record_id": (
                        str(record_id)
                        if record_id is not None else None
                    ),
                    "details": details
                }
            )

        print("Security event recorded successfully!")
        return result.lastrowid

    except Exception as error:
        print("Failed to record security event!")
        print("Error:", error)
        return None


# Return database engine to other modules
def get_database_engine():
    return engine


if __name__ == "__main__":
    test_connection()

