
# Student Management Module
import re
import streamlit as st
import pandas as pd
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from db_connection import get_database_engine


def validate_student(name, email, age, department):
    """Validate student details before saving."""

    if not name.strip():
        return "Student name is required."

    if not email.strip():
        return "Email address is required."

    email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.fullmatch(email_pattern, email.strip()):
        return "Please enter a valid email address, such as name@example.com."

    if not department.strip():
        return "Department is required."

    if not 1 <= int(age) <= 120:
        return "Age must be between 1 and 120."

    return None


def show_student_management():

    st.title("🎓 Student Management")
    st.write("Add, update, view and delete student records.")

    engine = get_database_engine()

    # Load students from the database
    def load_students():
        with engine.connect() as connection:
            return pd.read_sql(
                text("""
                    SELECT student_id, student_name, email, age, department
                    FROM students
                    ORDER BY student_id
                """),
                connection
            )

    students = load_students()

    st.subheader("Current Student Records")
    st.dataframe(students, use_container_width=True)

    tab1, tab2, tab3 = st.tabs([
        "➕ Add Student",
        "✏️ Update Student",
        "🗑️ Delete Student"
    ])

    # ---------------- ADD STUDENT ----------------
    with tab1:
        st.subheader("Add a New Student")

        with st.form("add_student_form"):

            student_id = st.number_input(
                "Student ID",
                min_value=1,
                step=1
            )

            student_name = st.text_input("Student Name")
            email = st.text_input("Email")

            age = st.number_input(
                "Age",
                min_value=1,
                max_value=120,
                value=18,
                step=1
            )

            department = st.text_input("Department")

            add_button = st.form_submit_button("Add Student")

            if add_button:

                error_message = validate_student(
                    student_name, email, age, department
                )

                if error_message:
                    st.error(error_message)

                else:
                    try:
                        with engine.begin() as connection:

                            connection.execute(
                                text("""
                                    INSERT INTO students
                                    (student_id, student_name, email, age, department)
                                    VALUES
                                    (:student_id, :student_name, :email, :age, :department)
                                """),
                                {
                                    "student_id": int(student_id),
                                    "student_name": student_name.strip(),
                                    "email": email.strip(),
                                    "age": int(age),
                                    "department": department.strip()
                                }
                            )

                            connection.execute(
                                text("""
                                    INSERT INTO audit_logs
                                    (username, action, table_name, record_id,
                                     event_time, details, record_source)
                                    VALUES
                                    (:username, 'INSERT', 'students', :record_id,
                                     NOW(), :details, 'REAL')
                                """),
                                {
                                    "username": "app_admin",
                                    "record_id": str(int(student_id)),
                                    "details": "Student record added through Student Management"
                                }
                            )

                        st.success("Student added successfully!")
                        st.rerun()

                    except IntegrityError:
                        st.error(
                            "This Student ID already exists. "
                            "Please enter a different ID."
                        )

                    except Exception:
                        st.error(
                            "Unable to add student. "
                            "Please check the database connection or contact the administrator."
                        )

    # ---------------- UPDATE STUDENT ----------------
    with tab2:
        st.subheader("Update Student Details")

        if not students.empty:

            student_options = students["student_id"].tolist()

            selected_id = st.selectbox(
                "Select Student ID",
                student_options,
                key="update_student_id"
            )

            selected_student = students[
                students["student_id"] == selected_id
            ].iloc[0]

            with st.form("update_student_form"):

                new_name = st.text_input(
                    "Student Name",
                    value=(
                        "" if pd.isna(selected_student["student_name"])
                        else str(selected_student["student_name"])
                    )
                )

                new_email = st.text_input(
                    "Email",
                    value=(
                        "" if pd.isna(selected_student["email"])
                        else str(selected_student["email"])
                    )
                )

                new_age = st.number_input(
                    "Age",
                    min_value=1,
                    max_value=120,
                    value=(
                        18 if pd.isna(selected_student["age"])
                        else max(1, min(120, int(selected_student["age"])))
                    ),
                    step=1
                )

                new_department = st.text_input(
                    "Department",
                    value=(
                        "" if pd.isna(selected_student["department"])
                        else str(selected_student["department"])
                    )
                )

                update_button = st.form_submit_button("Update Student")

                if update_button:

                    error_message = validate_student(
                        new_name, new_email, new_age, new_department
                    )

                    if error_message:
                        st.error(error_message)

                    else:
                        try:
                            with engine.begin() as connection:

                                connection.execute(
                                    text("""
                                        UPDATE students
                                        SET student_name = :name,
                                            email = :email,
                                            age = :age,
                                            department = :department
                                        WHERE student_id = :student_id
                                    """),
                                    {
                                        "name": new_name.strip(),
                                        "email": new_email.strip(),
                                        "age": int(new_age),
                                        "department": new_department.strip(),
                                        "student_id": int(selected_id)
                                    }
                                )

                                connection.execute(
                                    text("""
                                        INSERT INTO audit_logs
                                        (username, action, table_name, record_id,
                                         event_time, details, record_source)
                                        VALUES
                                        (:username, 'UPDATE', 'students', :record_id,
                                         NOW(), :details, 'REAL')
                                    """),
                                    {
                                        "username": "app_admin",
                                        "record_id": str(selected_id),
                                        "details": "Student record updated through Student Management"
                                    }
                                )

                            st.success("Student updated successfully!")
                            st.rerun()

                        except Exception:
                            st.error(
                                "Unable to update student. "
                                "Please check the database connection or contact the administrator."
                            )

        else:
            st.info("No student records available to update.")

    # ---------------- DELETE STUDENT ----------------
    with tab3:
        st.subheader("Delete a Student")

        if not students.empty:

            delete_id = st.selectbox(
                "Select Student ID to Delete",
                students["student_id"].tolist(),
                key="delete_student_id"
            )

            student_to_delete = students[
                students["student_id"] == delete_id
            ].iloc[0]

            st.warning(
                f"You selected: {student_to_delete['student_name']} "
                f"(ID: {delete_id}). Deletion is permanent."
            )

            confirm_delete = st.checkbox(
                "I confirm that I want to permanently delete this student.",
                key="confirm_student_delete"
            )

            if st.button("Delete Student", type="primary"):

                if not confirm_delete:
                    st.error("Please confirm before deleting.")

                else:
                    try:
                        with engine.begin() as connection:

                            result = connection.execute(
                                text("""
                                    DELETE FROM students
                                    WHERE student_id = :student_id
                                """),
                                {"student_id": int(delete_id)}
                            )

                            if result.rowcount == 1:

                                connection.execute(
                                    text("""
                                        INSERT INTO audit_logs
                                        (username, action, table_name, record_id,
                                         event_time, details, record_source)
                                        VALUES
                                        (:username, 'DELETE', 'students', :record_id,
                                         NOW(), :details, 'REAL')
                                    """),
                                    {
                                        "username": "app_admin",
                                        "record_id": str(delete_id),
                                        "details": "Student record deleted through Student Management"
                                    }
                                )

                                st.success("Student deleted successfully!")

                            else:
                                st.warning("Student record was not found.")

                        st.rerun()

                    except Exception:
                        st.error(
                            "Unable to delete student. "
                            "Please check the database connection or contact the administrator."
                        )

        else:
            st.info("No student records available to delete.")
