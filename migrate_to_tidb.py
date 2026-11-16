
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

# Local MySQL connection
from db_connection import engine as local_engine

# TiDB Cloud connection
ca_path = Path(__file__).parent / os.getenv("TIDB_SSL_CA")

tidb_url = URL.create(
    "mysql+pymysql",
    username=os.getenv("TIDB_USER"),
    password=os.getenv("TIDB_PASSWORD"),
    host=os.getenv("TIDB_HOST"),
    port=4000,
    database="database_quality_investigator"
)

cloud_engine = create_engine(
    tidb_url,
    connect_args={"ssl": {"ca": str(ca_path)}},
    pool_pre_ping=True
)

tables = {
    "students": [
        "student_id", "student_name", "email", "age", "department"
    ],
    "audit_logs": [
        "id", "username", "ip_address", "user_agent", "action",
        "table_name", "record_id", "event_time", "details", "record_source"
    ]
}

try:
    # Check cloud tables are empty before copying
    with cloud_engine.connect() as connection:
        for table in tables:
            count = connection.execute(
                text(f"SELECT COUNT(*) FROM `{table}`")
            ).scalar()
            if count != 0:
                raise RuntimeError(
                    f"Cloud table {table} is not empty. Migration stopped."
                )

    for table, columns in tables.items():
        column_list = ", ".join(f"`{c}`" for c in columns)
        placeholders = ", ".join(f":{c}" for c in columns)

        with local_engine.connect() as connection:
            rows = connection.execute(
                text(f"SELECT {column_list} FROM `{table}`")
            ).mappings().all()

        if rows:
            with cloud_engine.begin() as connection:
                connection.execute(
                    text(
                        f"INSERT INTO `{table}` ({column_list}) "
                        f"VALUES ({placeholders})"
                    ),
                    [dict(row) for row in rows]
                )

        print(f"{table}: copied {len(rows)} records")

    print("Migration completed successfully!")

except Exception as error:
    print("Migration failed:", error)

finally:
    local_engine.dispose()
    cloud_engine.dispose()
