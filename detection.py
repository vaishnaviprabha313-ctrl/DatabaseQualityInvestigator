

import pandas as pd
from pathlib import Path
from db_connection import engine
from sklearn.ensemble import IsolationForest


def detect_issues():
    print("\nStarting student data quality investigation...\n")

    query = "SELECT * FROM students"

    try:
        df = pd.read_sql(query, engine)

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
            suspicious_ages = df[
                (df["age"] < 0) | (df["age"] > 100)
            ]
            print("Suspicious ages:", len(suspicious_ages))

    except Exception as error:
        print("Student investigation error:", error)


def detect_security_anomalies():
    print("\nStarting security anomaly investigation...\n")

    file_path = Path("data/processed/cleaned_audit_logs.csv")

    if not file_path.exists():
        print("Cleaned audit log file not found.")
        print("Run preprocessing first.")
        return

    df = pd.read_csv(file_path)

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

    print("\nRecord source summary:")
    print(df["record_source"].value_counts(dropna=False))

    print("\nHigh-impact security actions:")

    high_impact_actions = ["DELETE", "DROP", "TRUNCATE", "ALTER"]

    high_impact = df[
        df["action"].astype(str).str.upper().isin(high_impact_actions)
    ]

    if not high_impact.empty:
        print(high_impact[
            ["username", "action", "ip_address", "record_source"]
        ].to_string(index=False))
    else:
        print("No high-impact actions found.")

    print("\nUPDATE activities:")

    updates = df[
        df["action"].astype(str).str.upper() == "UPDATE"
    ]

    if not updates.empty:
        print(updates[
            ["username", "action", "ip_address", "record_source"]
        ].to_string(index=False))
    else:
        print("No UPDATE activities found.")

    print("\nActivity by username:")
    print(df["username"].value_counts())

    print("\nActivity by IP address:")
    print(df["ip_address"].value_counts())

    # Prepare features for Isolation Forest
    df["action_encoded"] = pd.factorize(df["action"])[0]
    df["username_encoded"] = pd.factorize(df["username"])[0]
    df["ip_encoded"] = pd.factorize(df["ip_address"])[0]

    features = [
        "action_encoded",
        "username_encoded",
        "ip_encoded",
        "event_hour",
        "event_day",
        "is_weekend"
    ]

    df[features] = df[features].apply(
        pd.to_numeric, errors="coerce"
    )

    df[features] = df[features].fillna(0)

    print("\nRunning Isolation Forest...")

    if len(df) >= 10:
        model = IsolationForest(
            contamination=0.2,
            random_state=42
        )

        predictions = model.fit_predict(df[features])

        df["anomaly_status"] = predictions
        df["anomaly_status"] = df["anomaly_status"].map({
            1: "Normal",
            -1: "Anomaly"
        })

        df["anomaly_score"] = model.decision_function(
            df[features]
        )

        anomalies = df[
            df["anomaly_status"] == "Anomaly"
        ]

        print("\nAnomalies detected:", len(anomalies))

        if not anomalies.empty:
            print(anomalies[
                [
                    "username",
                    "action",
                    "event_time",
                    "ip_address",
                    "record_source",
                    "anomaly_score"
                ]
            ].to_string(index=False))
        else:
            print("No anomalies detected.")

    else:
        print(
            "Not enough records for Isolation Forest. "
            "At least 10 records are required."
        )

        df["anomaly_status"] = "Not evaluated"
        df["anomaly_score"] = None

    # Save investigation report
    report_dir = Path("data/reports")
    report_dir.mkdir(parents=True, exist_ok=True)

    report_path = report_dir / "security_investigation_report.csv"

    df.to_csv(report_path, index=False)

    print("\nSecurity investigation report saved:")
    print(report_path.resolve())

    print("\nSecurity investigation completed!")


if __name__ == "__main__":
    detect_issues()
    detect_security_anomalies()
