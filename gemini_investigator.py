import os

import streamlit as st
from dotenv import load_dotenv
from google import genai

from openai_investigator import get_quality_metrics


DEFAULT_GEMINI_MODEL = "gemini-4-hydrogen"

SUPPORTED_GEMINI_MODELS = [
    "gemini-4-hydrogen",
    "gemini-4-argon",
    "gemini-4-neon",
    "gemini-4-carbon",
    "gemini-3.5-flash-lite",
]

SYSTEM_INSTRUCTION = (
    "You are an expert database quality investigator. "
    "Analyze the supplied aggregate database quality metrics for a student database. "
    "Identify data quality problems, explain their operational and analytical impact, "
    "and recommend practical corrective actions (such as validation rules, SQL constraints, "
    "and cleanup steps). "
    "Do not assume access to individual student records. "
    "Present your report with clear headings and bullet points."
)

METRIC_ROWS = [
    [
        ("Total Records", "total_records"),
        ("Missing Names", "missing_names"),
        ("Missing Emails", "missing_emails"),
    ],
    [
        ("Invalid Emails", "invalid_emails"),
        ("Missing Ages", "missing_ages"),
        ("Invalid Ages", "invalid_ages"),
    ],
    [
        ("Missing Departments", "missing_departments"),
        ("Duplicate Student IDs", "duplicate_student_ids"),
    ],
]


def _clean_secret_value(value):
    """Strip whitespace and accidental surrounding quotes, ignoring placeholders."""
    if not value:
        return None
    cleaned = str(value).strip().strip('"').strip("'").strip()
    if not cleaned or cleaned.startswith("your_") or cleaned == "YOUR_API_KEY":
        return None
    return cleaned


def _get_secret(key):
    """Safely read a setting from environment variables or Streamlit secrets."""
    value = _clean_secret_value(os.getenv(key))
    if value:
        return value
    try:
        if key in st.secrets:
            return _clean_secret_value(st.secrets[key])
    except Exception:
        pass
    return None


def get_gemini_config():
    """Return the configured Gemini API key and default model name."""
    load_dotenv()
    api_key = _get_secret("GEMINI_API_KEY") or _get_secret("GOOGLE_API_KEY")
    model = _get_secret("GEMINI_MODEL") or DEFAULT_GEMINI_MODEL
    return api_key, model


def generate_gemini_analysis(
    metrics,
    model=None,
    api_key=None,
    follow_up_question=None,
    previous_interaction_id=None,
):
    """Generate AI quality analysis or follow-up response via Gemini Interactions API."""
    configured_key, configured_model = get_gemini_config()
    resolved_key = _clean_secret_value(api_key) or configured_key
    selected_model = model or configured_model

    if not resolved_key:
        return None, None, (
            "Gemini API key is not configured. "
            "Add GEMINI_API_KEY to .env, Streamlit Cloud Secrets, or enter it below."
        )

    prompt = (
        follow_up_question.strip()
        if follow_up_question
        else (
            "Analyze these aggregate database quality metrics and provide a "
            f"structured data quality investigation report:\n{metrics}"
        )
    )

    request_kwargs = {
        "model": selected_model,
        "system_instruction": SYSTEM_INSTRUCTION,
        "input": prompt,
    }
    if previous_interaction_id:
        request_kwargs["previous_interaction_id"] = previous_interaction_id

    try:
        with genai.Client(api_key=resolved_key) as client:
            interaction = client.interactions.create(**request_kwargs)
        return interaction.output_text, interaction.id, None
    except Exception as error:
        return None, None, str(error)


def _render_metrics_grid(metrics):
    """Render database quality metrics using a uniform column grid."""
    for row in METRIC_ROWS:
        cols = st.columns(len(row))
        for col, (label, key) in zip(cols, row):
            col.metric(label, metrics[key])


def show_gemini_investigator():
    """Render the Gemini AI Database Quality Investigator page."""
    st.title("Gemini-Based Database Quality Investigator")
    st.write(
        "Analyze database quality using local Python metrics "
        "and Google Gemini AI recommendations."
    )
    st.divider()

    st.subheader("Database Quality Metrics")
    try:
        metrics = get_quality_metrics()
        st.success("Database quality metrics loaded successfully.")
    except Exception as error:
        st.error("Unable to retrieve database quality metrics.")
        st.code(f"{type(error).__name__}: {error}")
        return

    st.caption(
        "All quality metrics are calculated locally. "
        "Individual student names, emails, and raw records are not sent to Gemini."
    )

    _render_metrics_grid(metrics)

    st.divider()
    st.subheader("Database Quality Summary")

    issues = sum(
        metrics[key]
        for key in metrics
        if key != "total_records"
    )

    if metrics["total_records"] == 0:
        st.warning("The students table is currently empty.")
    elif issues == 0:
        st.success("No quality issues were detected by these checks.")
    else:
        st.warning(
            f"{issues} quality issue occurrences detected. "
            "Review the metrics above."
        )

    st.divider()
    st.subheader("Gemini AI Investigation")

    api_key, configured_model = get_gemini_config()
    model_options = (
        SUPPORTED_GEMINI_MODELS
        if configured_model in SUPPORTED_GEMINI_MODELS
        else [configured_model] + SUPPORTED_GEMINI_MODELS
    )
    selected_model = st.selectbox(
        "Gemini Model",
        options=model_options,
        index=model_options.index(configured_model),
        help="Defaults to GEMINI_MODEL in .env or gemini-4-hydrogen.",
    )

    if not api_key:
        st.info(
            "Gemini API key is not configured in .env or Streamlit Secrets yet. "
            "You can add GEMINI_API_KEY in Streamlit Cloud (Manage app -> ⋮ -> Settings -> Secrets) "
            "or paste a key below for this session."
        )
        session_key = st.text_input(
            "Gemini API Key (session only)",
            type="password",
            placeholder="Paste your Gemini API key here...",
            key="gemini_session_api_key",
        )
        api_key = _clean_secret_value(session_key)

    if st.button(
        "Analyze Quality with Gemini",
        type="primary",
        disabled=not bool(api_key),
    ):
        with st.spinner("Gemini is investigating database quality..."):
            report, interaction_id, error = generate_gemini_analysis(
                metrics,
                model=selected_model,
                api_key=api_key,
            )

        if error:
            st.error("Gemini analysis could not be completed.")
            st.code(error)
            if "API_KEY_INVALID" in error:
                st.caption(
                    "Tip: Verify GEMINI_API_KEY in Streamlit Cloud (Manage app -> ⋮ -> Settings -> Secrets) "
                    "is your valid key without extra spaces or placeholder text."
                )
            elif "503" in error or "service_unavailable" in error:
                st.caption(
                    "Tip: This model is temporarily experiencing high demand. "
                    "Try selecting `gemini-3.5-flash-lite` or `gemini-4-argon` above."
                )
        elif report:
            st.session_state["gemini_report"] = report
            st.session_state["gemini_interaction_id"] = interaction_id
            st.session_state["gemini_followups"] = []
            st.success("Gemini investigation completed successfully.")
        else:
            st.warning("Gemini did not return an analysis.")

    if "gemini_report" in st.session_state:
        st.subheader("Gemini Investigation Report")
        st.markdown(st.session_state["gemini_report"])

        for item in st.session_state.get("gemini_followups", []):
            st.divider()
            st.markdown(f"**Follow-up:** {item['question']}")
            st.markdown(item["answer"])

        st.divider()
        follow_up = st.text_input(
            "Ask Gemini a follow-up question about these metrics",
            placeholder="e.g., What SQL constraints or cleanup queries should I run first?",
            key="gemini_followup_input",
        )
        if st.button(
            "Ask Follow-Up",
            disabled=not (bool(api_key) and bool(follow_up.strip())),
        ):
            with st.spinner("Gemini is preparing a follow-up answer..."):
                answer, new_id, error = generate_gemini_analysis(
                    metrics,
                    model=selected_model,
                    api_key=api_key,
                    follow_up_question=follow_up,
                    previous_interaction_id=st.session_state.get("gemini_interaction_id"),
                )

            if error:
                st.error("Gemini follow-up request could not be completed.")
                st.code(error)
            elif answer:
                st.session_state["gemini_interaction_id"] = new_id
                st.session_state.setdefault("gemini_followups", []).append(
                    {"question": follow_up.strip(), "answer": answer}
                )
                st.rerun()
            else:
                st.warning("Gemini did not return a follow-up response.")
