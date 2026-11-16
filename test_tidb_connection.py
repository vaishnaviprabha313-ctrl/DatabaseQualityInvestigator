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
    port=int(os.getenv("TIDB_PORT", "4000")),
    database=os.getenv("TIDB_DATABASE", "sys"),
)

engine = create_engine(
    url,
    connect_args={
        "ssl": {"ca": str(ca_path)}
    },
    pool_pre_ping=True
)

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT VERSION()"))
        print("TiDB connection successful!")
        print("Database version:", result.scalar())
except Exception as error:
    print("Connection failed:", error)
finally:
    engine.dispose()