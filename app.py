



import sys
import subprocess
from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st
from sqlalchemy import text
from streamlit_autorefresh import st_autorefresh


# ==========================================================
# 1. APPLICATION CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

REPORT_PATH = (
    BASE_DIR
    / "data"
    / "reports"
    / "security_investigation_report.csv"
)

st.set_page_config(
    page_title="Database Quality Investigator",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# 2. APPLICATION DESIGN
# ==========================================================

st.markdown("""
<style>

.stApp {
    background-color: #f3f6fb;
    color: #14243a;
}

[data-testid="stAppViewContainer"] {
    background-color: #f3f6fb;
}

[data-testid="stMain"] {
    color: #14243a;
}

[data-testid="stMainBlockContainer"] {
    color: #14243a;
}

h1, h2, h3, h4, h5, p, label {
    color: #14243a !important;
}

.stMarkdown,
.stMarkdown p {
    color: #334155;
}

[data-testid="stSidebar"] {
    background-color: #14243a;
}

[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

div[data-testid="stMetric"] {
    background-color: #ffffff;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #dce4ef;
}

[data-testid="stMetricLabel"] {
    color: #475569 !important;
}

[data-testid="stMetricValue"] {
    color: #14243a !important;
}

.stButton button,
.stDownloadButton button {
    border-radius: 8px;
    font-weight: 600;
}

[data-testid="stDataFrame"] {
    background-color: #ffffff;
    border-radius: 10px;
}

hr {
    border-color: #dce4ef;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# 3. DATABASE CONNECTION
# ==========================================================

@st.cache_resource
def get_engine():

    from db_connection import get_database_engine

    return get_database_engine()


def fetch_live_data():

    engine = get_engine()

    with engine.connect() as connection:

        student_count = connection.execute(
            text("SELECT COUNT(*) FROM students")
        ).scalar_one()

        audit_count = connection.execute(
            text("SELECT COUNT(*) FROM audit_logs")
        ).scalar_one()

        recent_logs = pd.read_sql(
            text("""
                SELECT *
                FROM audit_logs
                ORDER BY event_time DESC, id DESC
                LIMIT 10
            """),
            connection
        )

    return student_count, audit_count, recent_logs


# ==========================================================
# 4. INSERT A TEST AUDIT EVENT
# ==========================================================

def add_test_audit_event():

    engine = get_engine()

    with engine.begin() as connection:

        result = connection.execute(
            text("""
                INSERT INTO audit_logs (
                    username,
                    ip_address,
                    user_agent,
                    action,
                    table_name,
                    record_id,
                    event_time,
                    details,
                    record_source
                )
                VALUES (
                    :username,
                    :ip_address,
                    :user_agent,
                    :action,
                    :table_name,
                    :record_id,
                    CURRENT_TIMESTAMP,
                    :details,
                    :record_source
                )
            """),
            {
                "username": "demo_user",
                "ip_address": "127.0.0.1",
                "user_agent": "DQI Streamlit Demo",
                "action": "LOGIN",
                "table_name": None,
                "record_id": None,
                "details": "Live application demonstration event",
                "record_source": "TEST"
            }
        )

        event_id = result.lastrowid

    return event_id


# ==========================================================
# 5. RUN EXISTING PROJECT MODULES
# ==========================================================

def run_task(command):

    result = subprocess.run(
        [sys.executable] + command,
        cwd=BASE_DIR,
        capture_output=True,
        text=True,
        timeout=180
    )

    output = result.stdout

    if result.stderr:
        output += "\n" + result.stderr

    return result.returncode, output


def display_task_result(code, output):

    if output:
        st.code(output)

    if code == 0:
        st.success("Operation completed successfully!")

    else:
        st.error("Operation failed. Check the output above.")


# ==========================================================
# 6. SIDEBAR NAVIGATION
# ==========================================================

st.sidebar.title("🛡️ DQI")

st.sidebar.caption(
    "DATABASE QUALITY INVESTIGATOR"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "APPLICATION MENU",
    [
        "Dashboard",
        "Student Management",
        "Data Profiling",
        "Data Cleaning",
        "Security Investigation",
        "Recommendations",
        "Live Monitor",
        "Reports",
        "Gemini AI Investigator",
        "OpenAI AI Investigator"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("""
**Technology Stack**

- Python
- Streamlit
- MySQL
- TiDB Cloud
- Pandas
- Scikit-learn
- Gemini API
- OpenAI API
""")

st.sidebar.divider()

st.sidebar.caption(
    "Database Intelligence Platform"
)


# ==========================================================
# 7. APPLICATION HEADER
# ==========================================================

st.markdown("""
<h1 style="color:#14243a;">
🛡️ Database Quality Investigator
</h1>

<p style="color:#64748b;">
Database Quality & Security Monitoring Platform
</p>
""", unsafe_allow_html=True)

st.write("")


# ==========================================================
# 8. DASHBOARD
# ==========================================================

if page == "Dashboard":

    st.subheader("📊 Dashboard Overview")

    if st.button("🔄 Refresh Dashboard"):
        st.rerun()

    try:

        students, audits, recent = fetch_live_data()

        st.success("Database connected successfully")

        col1, col2, col3 = st.columns(3)

        col1.metric("Student Records", students)
        col2.metric("Audit Records", audits)
        col3.metric("Database Status", "ONLINE")

        st.caption(
            "Statistics retrieved directly from your database."
        )

        st.divider()

        st.subheader("📋 Latest Database Activities")

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Last updated: "
            + datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        )

    except Exception as error:

        st.error("Unable to connect to the database.")
        st.exception(error)


# ==========================================================
# 9. STUDENT MANAGEMENT
# ==========================================================

elif page == "Student Management":

    from student_management import show_student_management

    show_student_management()


# ==========================================================
# 10. DATA PROFILING
# ==========================================================

elif page == "Data Profiling":

    st.subheader("🔍 Data Quality Profiling")

    st.write(
        "Analyse current student records to identify "
        "missing values, duplicates and data quality issues."
    )

    if st.button(
        "▶ Run Data Profiling",
        type="primary"
    ):

        with st.spinner("Analysing student records..."):

            code, output = run_task(
                ["profiling.py"]
            )

        st.session_state["profiling_result"] = (
            code,
            output
        )

    if "profiling_result" in st.session_state:

        code, output = st.session_state["profiling_result"]

        display_task_result(code, output)


# ==========================================================
# 11. DATA CLEANING
# ==========================================================

elif page == "Data Cleaning":

    st.subheader("🧹 Audit Log Preprocessing")

    st.write(
        "Clean and prepare current audit log records "
        "for further analysis."
    )

    if st.button(
        "▶ Run Data Cleaning",
        type="primary"
    ):

        with st.spinner("Cleaning audit log data..."):

            code, output = run_task(
                ["-m", "preprocessing.data_cleaning"]
            )

        st.session_state["cleaning_result"] = (
            code,
            output
        )

    if "cleaning_result" in st.session_state:

        code, output = st.session_state["cleaning_result"]

        display_task_result(code, output)


# ==========================================================
# 12. SECURITY INVESTIGATION
# ==========================================================

elif page == "Security Investigation":

    st.subheader("🚨 Security Investigation")

    st.write(
        "Investigate current database audit activities "
        "and identify potential anomalies."
    )

    st.info(
        "The application preprocesses audit logs "
        "before running the security investigation."
    )

    if st.button(
        "▶ Start Security Investigation",
        type="primary"
    ):

        with st.spinner(
            "Preprocessing and investigating audit logs..."
        ):

            clean_code, clean_output = run_task(
                ["-m", "preprocessing.data_cleaning"]
            )

            if clean_code == 0:

                detect_code, detect_output = run_task(
                    ["detection.py"]
                )

            else:

                detect_code = clean_code

                detect_output = (
                    "Investigation stopped because preprocessing failed."
                )

        st.session_state["security_result"] = (
            clean_code,
            clean_output,
            detect_code,
            detect_output
        )

    if "security_result" in st.session_state:

        (
            clean_code,
            clean_output,
            detect_code,
            detect_output
        ) = st.session_state["security_result"]

        with st.expander(
            "Preprocessing Results",
            expanded=False
        ):

            display_task_result(
                clean_code,
                clean_output
            )

        with st.expander(
            "Security Investigation Results",
            expanded=True
        ):

            display_task_result(
                detect_code,
                detect_output
            )

    if REPORT_PATH.exists():

        st.divider()

        st.subheader("Investigation Report")

        st.download_button(
            "⬇ Download Security Report",
            data=REPORT_PATH.read_bytes(),
            file_name="security_investigation_report.csv",
            mime="text/csv"
        )


# ==========================================================
# 13. RECOMMENDATIONS
# ==========================================================

elif page == "Recommendations":

    st.subheader("💡 Data Quality Recommendations")

    st.write(
        "Generate recommendations based on current "
        "student database records."
    )

    if st.button(
        "▶ Generate Recommendations",
        type="primary"
    ):

        with st.spinner("Generating recommendations..."):

            code, output = run_task(
                ["recommendations.py"]
            )

        st.session_state["recommendation_result"] = (
            code,
            output
        )

    if "recommendation_result" in st.session_state:

        code, output = st.session_state["recommendation_result"]

        display_task_result(code, output)


# ==========================================================
# 14. LIVE DATABASE MONITOR
# ==========================================================

elif page == "Live Monitor":

    st.subheader("📡 Live Database Monitor")

    st.write(
        "Monitor current database records and recent "
        "audit activities with automatic refresh."
    )

    st_autorefresh(
        interval=5000,
        limit=None,
        key="database_live_refresh"
    )

    st.divider()

    st.subheader("🧪 Live Event Demonstration")

    st.write(
        "Insert a clearly labelled TEST audit event "
        "into the connected database."
    )

    if st.button(
        "➕ Add Test Audit Event",
        type="primary"
    ):

        try:

            event_id = add_test_audit_event()

            st.success(
                f"Test event inserted successfully! ID: {event_id}"
            )

        except Exception as error:

            st.error("Could not insert test event.")
            st.exception(error)

    st.divider()

    try:

        students, audits, recent = fetch_live_data()

        st.success("Live database connection active")

        col1, col2 = st.columns(2)

        col1.metric(
            "Current Student Records",
            students
        )

        col2.metric(
            "Current Audit Events",
            audits
        )

        st.divider()

        st.subheader("📋 Latest 10 Audit Events")

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Last refreshed: "
            + datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        )

        st.caption(
            "Automatic refresh interval: 5 seconds"
        )

    except Exception as error:

        st.error(
            "Unable to retrieve live database information."
        )

        st.exception(error)


# ==========================================================
# 15. REPORTS
# ==========================================================

elif page == "Reports":

    st.subheader("📁 Investigation Reports")

    if REPORT_PATH.exists():

        report = pd.read_csv(REPORT_PATH)

        st.success("Investigation report available")

        st.subheader("Report Preview")

        st.dataframe(
            report,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇ Download CSV Report",
            data=REPORT_PATH.read_bytes(),
            file_name="security_investigation_report.csv",
            mime="text/csv"
        )

        st.caption(
            f"Report file: {REPORT_PATH.name}"
        )

    else:

        st.warning(
            "No investigation report found. "
            "Run Security Investigation first."
        )


# ==========================================================
# 16. GEMINI AI INVESTIGATOR
# ==========================================================

elif page == "Gemini AI Investigator":

    from gemini_investigator import show_gemini_investigator

    show_gemini_investigator()


# ==========================================================
# 17. OPENAI AI INVESTIGATOR
# ==========================================================

elif page == "OpenAI AI Investigator":

    from openai_investigator import show_openai_investigator

    show_openai_investigator()


# ==========================================================
# 18. APPLICATION FOOTER
# ==========================================================

st.divider()

st.markdown("""
<p style="text-align:center; color:#64748b;">
Database Quality Investigator
<br>
Python | Streamlit | MySQL | TiDB Cloud
<br>
Gemini API & OpenAI API
<br>
Database Intelligence Platform
</p>
""", unsafe_allow_html=True)
