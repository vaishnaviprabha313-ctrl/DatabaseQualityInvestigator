
import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest

from db_connection import get_database_engine


BASE_DIR = Path(__file__).resolve().parent
PROCESSED_FILE = BASE_DIR / "data" / "processed" / "cleaned_audit_logs.csv"
REPORT_DIR = BASE_DIR / "data" / "reports"


def detect_issues():
    """Investigate student data quality directly from the database."""

    print("\nStarting student data quality investigation...\n")

    try:
        engine = get_database_engine()
        df = pd.read_sql("SELECT * FROM students", engine)

        print("Student records loaded:", len(df))
        print("\nMissing values:")
        print(df.isnull().sum())
        print("\nDuplicate rows:", df.duplicated().sum())

        if "student_id" in df.columns:
            print(
                "Duplicate student IDs:",
                df["student_id"].duplicated().sum()
            )

        if "email" in df.columns:
            invalid_emails = df[
                df["email"].notna()
                & ~df["email"].astype(str).str.match(
                    r"^[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}$"
                )
            ]
            print("Invalid emails:", len(invalid_emails))

        if "age" in df.columns:
            ages = pd.to_numeric(df["age"], errors="coerce")
            suspicious_ages = df[
                (ages < 0) | (ages > 100)
            ]
            print("Suspicious ages:", len(suspicious_ages))

    except Exception as error:
        print("Student investigation error:", error)


def detect_security_anomalies():
    """Investigate the latest cleaned audit logs."""

    print("\nStarting security anomaly investigation...\n")

    if not PROCESSED_FILE.exists():
        print("Cleaned audit log file not found.")
        print("Run: python -m preprocessing.data_cleaning")
        return

    df = pd.read_csv(PROCESSED_FILE)

    if df.empty:
        print("No audit records available.")
        return

    print("Audit records loaded:", len(df))

    required_columns = [
        "username",
        "ip_address",
        "action",
        "event_hour",
        "event_day",
        "is_weekend",
        "record_source"
    ]

    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        print("Missing required columns:", missing_columns)
        return

    # Normalize important fields
    for column in ["username", "ip_address", "action", "record_source"]:
        df[column] = (
            df[column]
            .fillna("unknown")
            .astype(str)
            .str.strip()
        )

    df["action"] = df["action"].str.upper()

    # Initialize investigation results
    df["security_flag"] = "Normal"
    df["anomaly_status"] = "Not evaluated"
    df["anomaly_score"] = None

    # Detect high-impact actions
    high_impact_actions = ["DELETE", "DROP", "TRUNCATE", "ALTER"]

    high_impact_mask = df["action"].isin(high_impact_actions)
    df.loc[high_impact_mask, "security_flag"] = "High-impact action"

    print("\nHigh-impact security actions:")

    high_impact = df[high_impact_mask]

    if not high_impact.empty:
        print(
            high_impact[
                ["username", "action", "ip_address", "record_source"]
            ].to_string(index=False)
        )
    else:
        print("No high-impact actions found.")

    # Summarize user and IP activity
    print("\nActivity by username:")
    print(df["username"].value_counts().to_string())

    print("\nActivity by IP address:")
    print(df["ip_address"].value_counts().to_string())

    print("\nRecord source summary:")
    print(df["record_source"].value_counts(dropna=False).to_string())

    # Prepare machine learning features
    feature_columns = [
        "action_encoded",
        "username_encoded",
        "ip_encoded",
        "event_hour",
        "event_day",
        "is_weekend"
    ]

    df["action_encoded"] = pd.factorize(df["action"])[0]
    df["username_encoded"] = pd.factorize(df["username"])[0]
    df["ip_encoded"] = pd.factorize(df["ip_address"])[0]

    for column in ["event_hour", "event_day", "is_weekend"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df[feature_columns] = (
        df[feature_columns]
        .replace([float("inf"), float("-inf")], pd.NA)
        .fillna(0)
    )

    # Run Isolation Forest
    print("\nRunning Isolation Forest...")

    if len(df) >= 10:
        model = IsolationForest(
            contamination=0.2,
            random_state=42
        )

        predictions = model.fit_predict(df[feature_columns])

        df["anomaly_status"] = pd.Series(
            predictions,
            index=df.index
        ).map({
            1: "Normal",
            -1: "Anomaly"
        })

        df["anomaly_score"] = model.decision_function(
            df[feature_columns]
        )

        anomaly_mask = df["anomaly_status"] == "Anomaly"

        df.loc[
            anomaly_mask & (df["security_flag"] == "Normal"),
            "security_flag"
        ] = "Machine learning anomaly"

        anomalies = df[anomaly_mask]

        print("\nAnomalies detected:", len(anomalies))

        if not anomalies.empty:
            display_columns = [
                "username",
                "action",
                "event_time",
                "ip_address",
                "record_source",
                "anomaly_status",
                "anomaly_score",
                "security_flag"
            ]

            display_columns = [
                col for col in display_columns if col in anomalies.columns
            ]

            print(anomalies[display_columns].to_string(index=False))
        else:
            print("No anomalies detected.")

    else:
        print(
            "Not enough records for Isolation Forest. "
            "At least 10 records are required."
        )

    # Save investigation report
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report_path = REPORT_DIR / "security_investigation_report.csv"
    df.to_csv(report_path, index=False)

    print("\nSecurity investigation report saved:")
    print(report_path)

    print("\nSecurity investigation completed!")


if __name__ == "__main__":
    detect_issues()
    detect_security_anomalies()
