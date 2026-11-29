

import os
import re

import streamlit as st
import pandas as pd
from sqlalchemy import text
from dotenv import load_dotenv
from openai import OpenAI

from db_connection import get_database_engine


# ============================================================
# DATABASE QUALITY METRICS
# ============================================================

def get_quality_metrics():

    """Calculate database quality metrics locally."""

    engine = get_database_engine()

    with engine.connect() as connection:

        df = pd.read_sql_query(
            text("SELECT * FROM students"),
            connection
        )

    total = len(df)

    required_columns = [
        "student_id",
        "student_name",
        "email",
        "age",
        "department"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing database columns: {missing_columns}"
        )

    if total == 0:

        return {
            "total_records": 0,
            "missing_names": 0,
            "missing_emails": 0,
            "invalid_emails": 0,
            "missing_ages": 0,
            "invalid_ages": 0,
            "missing_departments": 0,
            "duplicate_student_ids": 0
        }

    # Missing value detection

    def is_missing(value):

        return (
            pd.isna(value)
            or str(value).strip() == ""
        )

    # Email validation

    def is_valid_email(value):

        if is_missing(value):
            return False

        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        return bool(
            re.match(pattern, str(value).strip())
        )

    # Age validation

    numeric_ages = pd.to_numeric(
        df["age"],
        errors="coerce"
    )

    missing_age_mask = df["age"].apply(is_missing)

    invalid_age_mask = (
        ~missing_age_mask
        & (
            numeric_ages.isna()
            | (numeric_ages < 1)
            | (numeric_ages > 120)
        )
    )

    # Calculate metrics

    metrics = {

        "total_records": total,

        "missing_names": int(
            df["student_name"].apply(is_missing).sum()
        ),

        "missing_emails": int(
            df["email"].apply(is_missing).sum()
        ),

        "invalid_emails": int(
            (
                ~df["email"].apply(is_missing)
                & ~df["email"].apply(is_valid_email)
            ).sum()
        ),

        "missing_ages": int(
            missing_age_mask.sum()
        ),

        "invalid_ages": int(
            invalid_age_mask.sum()
        ),

        "missing_departments": int(
            df["department"].apply(is_missing).sum()
        ),

        "duplicate_student_ids": int(
            df["student_id"].duplicated().sum()
        )
    }

    return metrics


# ============================================================
# OPENAI ANALYSIS
# ============================================================

def generate_openai_analysis(metrics):

    """Generate AI analysis using aggregate metrics only."""

    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv(
        "OPENAI_MODEL",
        "gpt-6.2-astra"
    )

    if not api_key:

        return None, (
            "OpenAI API key is not configured. "
            "Database metrics are still available."
        )

    try:

        client = OpenAI(
            api_key=api_key
        )

        response = client.responses.create(

            model=model,

            instructions=(
                "You are an expert database quality investigator. "
                "Analyze database quality metrics. "
                "Identify data quality problems, explain their impact, "
                "and recommend practical corrective actions. "
                "Provide a professional structured report. "
                "Do not assume access to individual student records."
            ),

            input=(
                "Analyze these aggregate database quality metrics:\n"
                f"{metrics}"
            )
        )

        return response.output_text, None

    except Exception as error:

        return None, str(error)


# ============================================================
# MAIN STREAMLIT PAGE
# ============================================================

def show_openai_investigator():

    load_dotenv()

    st.title(
        "OpenAI-Based Database Quality Investigator"
    )

    st.write(
        "Analyze database quality using Python metrics "
        "and AI-powered recommendations."
    )

    st.divider()

    # --------------------------------------------------------
    # DATABASE METRICS
    # --------------------------------------------------------

    st.subheader(
        "Database Quality Metrics"
    )

    try:

        metrics = get_quality_metrics()

        st.success(
            "Database quality metrics loaded successfully."
        )

    except Exception as error:

        st.error(
            "Unable to retrieve database quality metrics."
        )

        st.code(
            f"{type(error).__name__}: {error}"
        )

        return

    st.caption(
        "All quality metrics are calculated locally. "
        "Individual student names, emails and raw records "
        "are not sent to OpenAI."
    )

    # --------------------------------------------------------
    # METRIC CARDS
    # --------------------------------------------------------

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Records",
        metrics["total_records"]
    )

    col2.metric(
        "Missing Names",
        metrics["missing_names"]
    )

    col3.metric(
        "Missing Emails",
        metrics["missing_emails"]
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Invalid Emails",
        metrics["invalid_emails"]
    )

    col5.metric(
        "Missing Ages",
        metrics["missing_ages"]
    )

    col6.metric(
        "Invalid Ages",
        metrics["invalid_ages"]
    )

    col7, col8 = st.columns(2)

    col7.metric(
        "Missing Departments",
        metrics["missing_departments"]
    )

    col8.metric(
        "Duplicate Student IDs",
        metrics["duplicate_student_ids"]
    )

    # --------------------------------------------------------
    # QUALITY SUMMARY
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "Database Quality Summary"
    )

    issues = (
        metrics["missing_names"]
        + metrics["missing_emails"]
        + metrics["invalid_emails"]
        + metrics["missing_ages"]
        + metrics["invalid_ages"]
        + metrics["missing_departments"]
        + metrics["duplicate_student_ids"]
    )

    if metrics["total_records"] == 0:

        st.warning(
            "The students table is currently empty."
        )

    elif issues == 0:

        st.success(
            "No quality issues were detected by these checks."
        )

    else:

        st.warning(
            f"{issues} quality issue occurrences detected. "
            "Review the metrics above."
        )

    # --------------------------------------------------------
    # OPENAI AI INVESTIGATION
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "OpenAI AI Investigation"
    )

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:

        st.info(
            "OpenAI integration is not configured. "
            "Database quality monitoring is working normally. "
            "Add your API key to the .env file to enable AI analysis."
        )

    if st.button(
        "Analyze Quality with OpenAI",
        type="primary",
        disabled=not bool(api_key)
    ):

        with st.spinner(
            "OpenAI is investigating database quality..."
        ):

            report, error = generate_openai_analysis(
                metrics
            )

        if error:

            st.error(
                "OpenAI analysis could not be completed."
            )

            st.code(error)

        elif report:

            st.success(
                "AI investigation completed successfully."
            )

            st.subheader(
                "AI Investigation Report"
            )

            st.markdown(report)

        else:

            st.warning(
                "OpenAI did not return an analysis."
            )
