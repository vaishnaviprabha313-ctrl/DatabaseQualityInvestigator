

import pandas as pd
from db_connection import engine


def generate_recommendations():

    df = pd.read_sql("SELECT * FROM students", engine)

    print("\n========== DATA QUALITY RECOMMENDATIONS ==========")

    # 1. Missing values
    print("\n1. MISSING VALUES")

    for column in df.columns:
        missing = df[column].isnull().sum()

        if missing > 0:
            print(f"\nIssue: {column} has {missing} missing value(s).")
            print(f"Suggestion: Review and fill missing {column} values.")
            print("Do not insert guessed values without verification.")

    # 2. Duplicate records
    duplicates = df.duplicated().sum()

    print("\n2. DUPLICATE RECORDS")

    if duplicates > 0:
        print(f"Issue: {duplicates} duplicate row(s) detected.")
        print("Suggestion: Verify duplicate records before removing them.")

    # 3. Duplicate student IDs
    print("\n3. DUPLICATE STUDENT IDs")

    if "student_id" in df.columns:
        duplicate_ids = df[
            df["student_id"].duplicated(keep=False)
        ]

        if not duplicate_ids.empty:
            print("Issue: Duplicate student IDs detected.")
            print("Suggestion: Verify the correct ID for each student.")
            print("Student IDs should be unique.")
    else:
        print("The student_id column was not found.")

    # 4. Invalid emails
    print("\n4. INVALID EMAIL ADDRESSES")

    if "email" in df.columns:
        email_pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"

        invalid_emails = df[
            df["email"].notnull() &
            ~df["email"].astype(str).str.match(email_pattern, na=False)
        ]

        if not invalid_emails.empty:
            print("Issue: Invalid email addresses detected.")
            print("Suggestion: Ask for the correct email address.")
    else:
        print("The email column was not found.")

    # 5. Suspicious ages
    print("\n5. SUSPICIOUS AGE VALUES")

    if "age" in df.columns:
        ages = pd.to_numeric(df["age"], errors="coerce")

        suspicious_ages = df[
            (ages < 0) | (ages > 100)
        ]

        if not suspicious_ages.empty:
            print("Issue: Suspicious age values detected.")
            print("Suggestion: Verify the age with the original student record.")
    else:
        print("The age column was not found.")

    print("\n==================================================")


if __name__ == "__main__":
    generate_recommendations()
