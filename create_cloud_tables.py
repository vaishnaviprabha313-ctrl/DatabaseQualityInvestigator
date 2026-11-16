
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

ca_path = Path(__file__).parent / os.getenv("TIDB_SSL_CA")

url = URL.create(
    "mysql+pymysql",
    username=os.getenv("TIDB_USER"),
    password=os.getenv("TIDB_PASSWORD"),
    host=os.getenv("TIDB_HOST"),
    port=4000,
    database="database_quality_investigator"
)

engine = create_engine(
    url,
    connect_args={"ssl": {"ca": str(ca_path)}}
)

queries = [
    """
    CREATE TABLE IF NOT EXISTS students (
        student_id INT DEFAULT NULL,
        student_name VARCHAR(100) DEFAULT NULL,
        email VARCHAR(100) DEFAULT NULL,
        age INT DEFAULT NULL,
        department VARCHAR(50) DEFAULT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(100),
        ip_address VARCHAR(45),
        user_agent TEXT,
        action VARCHAR(50) NOT NULL,
        table_name VARCHAR(100),
        record_id VARCHAR(100),
        event_time DATETIME NOT NULL,
        details TEXT,
        record_source VARCHAR(20) NOT NULL DEFAULT 'REAL'
    )
    """
]

with engine.begin() as connection:
    for query in queries:
        connection.execute(text(query))

print("Both cloud tables created successfully!")

engine.dispose()
