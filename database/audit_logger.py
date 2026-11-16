


from sqlalchemy import text
from datetime import datetime, timezone

from db_connection import get_database_engine


def create_audit_table():
    engine = get_database_engine()

    query = """
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INT AUTO_INCREMENT PRIMARY KEY,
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

    with engine.begin() as connection:
        connection.execute(text(query))

    print("Audit logs table created successfully!")


def log_activity(
    username,
    action,
    ip_address=None,
    user_agent=None,
    table_name=None,
    record_id=None,
    details=None,
    record_source="REAL"
):
    engine = get_database_engine()

    query = text("""
        INSERT INTO audit_logs
        (
            username, ip_address, user_agent, action,
            table_name, record_id, event_time, details,
            record_source
        )
        VALUES (
            :username, :ip_address, :user_agent, :action,
            :table_name, :record_id, :event_time, :details,
            :record_source
        )
    """)

    with engine.begin() as connection:
        connection.execute(query, {
            "username": username,
            "ip_address": ip_address,
            "user_agent": user_agent,
            "action": action,
            "table_name": table_name,
            "record_id": record_id,
            "event_time": datetime.now(timezone.utc).replace(tzinfo=None),
            "details": details,
            "record_source": record_source
        })

    print("Activity recorded successfully!")


if __name__ == "__main__":
    create_audit_table()

    sample_events = [
        ("LOGIN", "127.0.0.1"),
        ("SELECT", "127.0.0.1"),
        ("INSERT", "127.0.0.1"),
        ("LOGIN", "192.168.1.10"),
        ("SELECT", "192.168.1.10"),
        ("UPDATE", "192.168.1.10"),
        ("LOGIN", "10.0.0.5"),
        ("SELECT", "10.0.0.5"),
        ("DELETE", "10.0.0.5"),
        ("DROP", "10.0.0.99")
    ]

    for action, ip in sample_events:
        log_activity(
            username="sample_user",
            action=action,
            ip_address=ip,
            user_agent="Sample Test Browser",
            details="Sample event for ML testing",
            record_source="TEST"
        )
