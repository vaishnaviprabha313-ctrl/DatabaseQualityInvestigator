import pandas as pd
from db_connection import engine

def profile_data():

    # Read student records from MySQL
    df = pd.read_sql("SELECT * FROM students", engine)

    print("\n========== DATA PROFILING REPORT ==========")

    # Total rows and columns
    print("\nTotal Records:", df.shape[0])
    print("Total Columns:", df.shape[1])

    # Column information
    print("\nColumn Data Types:")
    print(df.dtypes)

    # Missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Duplicate records
    print("\nDuplicate Records:", df.duplicated().sum())

    print("\n===========================================")

if __name__ == "__main__":
    profile_data()