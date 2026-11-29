
import os
import re

import streamlit as st
import pandas as pd
from sqlalchemy import text
from dotenv import load_dotenv
from openai import OpenAI

from db_connection import get_database_engine


def get_quality_metrics():
    """Calculate database quality metrics without exposing personal data."""

    engine = get_database_engine()

    with engine.connect() as connection:
        df = pd.read_sql(
            text("SELECT * FROM students"),
            connection
        )

    total = len(df)

    if total == 0:
        return {
            "total_records": 0,
            "missing_names": 0,
            "missing_emails": 0,
            "invalid_emails": 0,
            "missing_ages": 0,
            "invalid_ages": 0,
            "missing_departments": 0,
            "duplicate_student_ids": 0,
        }

    def is_missing(value):
        return pd.isna(value) or str(value).strip() == ""

    def is_valid_email(value):
        if is_missing(value):
            return False

        return bool(
            re.match(
                r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                str(value).strip()
            )
        )

    ages = pd.to_numeric(df["age"], errors="coerce")

    missing_age_mask = df["age"].apply(is_missing)

    metrics = {
        "total_records": total,

        "missing_names": int(
            df["student_name"].apply(is_missing).sum()
        ),

        "missing_emails": int(
            df["email"].apply(is_missing).sum()
        ),

        "invalid_emails": int(
            (~df["email"].apply(is_valid_email)).sum()
            - df["email"].apply(is_missing).sum()
        ),

        "missing_ages": int(
            missing_age_mask.sum()
        ),

        "invalid_ages": int(
            (
                (ages < 1) | (ages > 120)
            ).sum()
        ),

        "missing_departments": int(
            df["department"].apply(is_missing).sum()
        ),

        "duplicate_student_ids": int(
            df["student_id"].duplicated().sum()
        ),
    }

    return metrics


def show_openai_investigator():

    st.title("OpenAI-Based Database Quality Investigator")

    st.write(
        "Analyze student database quality and receive "
        "AI-powered recommendations for improving data."
    )

    load_dotenv()

    st.subheader("Database Quality Metrics")

    try:
        metrics = get_quality_metrics()

        st.caption(
            "These metrics are calculated locally using Python. "
            "Individual student names and email addresses are "
            "not sent to OpenAI."
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Records", metrics["total_records"])
        col2.metric("Missing Names", metrics["missing_names"])
        col3.metric("Missing Emails", metrics["missing_emails"])

        col4, col5, col6 = st.columns(3)

        col4.metric("Invalid Emails", metrics["invalid_emails"])
        col5.metric("Missing Ages", metrics["missing_ages"])
        col6.metric("Invalid Ages", metrics["invalid_ages"])

        col7, col8 = st.columns(2)

        col7.metric(
            "Missing Departments",
            metrics["missing_departments"]
        )

        col8.metric(
            "Duplicate Student IDs",
            metrics["duplicate_student_ids"]
        )

    except Exception as error:
        st.error(
            f"Could not read database quality metrics: {error}"
        )
        return

    st.divider()

    st.subheader("OpenAI AI Analysis")

    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")

    if not api_key or not model:

        st.info(
            "OpenAI analysis is not active yet. "
            "When you are ready, configure OPENAI_API_KEY "
            "and OPENAI_MODEL in your .env file. "
            "No API request will be made until these settings "
            "are configured and you click the analysis button."
        )

        return

    if st.button("Analyze Quality with OpenAI"):

        try:
            with st.spinner(
                "OpenAI is analyzing your database quality..."
            ):

                client = OpenAI(api_key=api_key)

                response = client.responses.create(
                    model=model,

                    instructions=(
                        "You are an expert database data quality investigator. "
                        "Analyze the supplied aggregate database quality metrics. "
                        "Explain the problems, their possible impact, and provide "
                        "practical recommendations to improve database quality. "
                        "Do not assume access to individual student records. "
                        "Present your answer with clear headings and bullet points."
                    ),

                    input=f"Database quality metrics:\n{metrics}"
                )

            st.success("OpenAI analysis completed successfully!")

            st.markdown(response.output_text)

        except Exception:
            st.error(
                "OpenAI analysis could not be completed. "
                "Please check your API key, model name, and API account."
            )




 