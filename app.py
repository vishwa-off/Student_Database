
import streamlit as st
import psycopg2
import pandas as pd
import json

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Student Record Management",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Record Management System")
st.write("Register students, store records and export data.")

# -----------------------------------
# DATABASE CONNECTION
# -----------------------------------

def get_connection():

    return psycopg2.connect(
        host=st.secrets["postgres"]["host"],
        database=st.secrets["postgres"]["database"],
        user=st.secrets["postgres"]["user"],
        password=st.secrets["postgres"]["password"],
        port=st.secrets["postgres"]["port"]
    )


# -----------------------------------
# INSERT STUDENT RECORD
# -----------------------------------

def insert_student(data):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
        INSERT INTO students (
            roll_no,
            name,
            department,
            batch,
            semester,
            section,
            course_code,
            course_name,
            assignment_marks,
            cgpa
        )
        VALUES (%s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s)
        """

        cursor.execute(query, data)

        connection.commit()

        cursor.close()

        return True, "Student record inserted successfully!"

    except psycopg2.errors.UniqueViolation:
        connection.rollback()
        return False, "This Roll Number already exists!"

    except Exception as e:
        connection.rollback()
        return False, str(e)

    finally:
        connection.close()


# -----------------------------------
# FETCH STUDENT RECORDS
# -----------------------------------

def fetch_students():

    connection = get_connection()

    try:
        query = "SELECT * FROM students ORDER BY student_id"

        df = pd.read_sql_query(query, connection)

        return df

    finally:
        connection.close()


# -----------------------------------
# STUDENT REGISTRATION FORM
# -----------------------------------

st.header("Student Registration")

with st.form("student_form"):

    col1, col2 = st.columns(2)

    with col1:

        roll_no = st.text_input("Roll Number")
        name = st.text_input("Student Name")
        department = st.text_input("Department")
        batch = st.text_input("Batch")
        semester = st.number_input(
            "Semester", min_value=1, max_value=8, step=1
        )

    with col2:

        section = st.text_input("Section")
        course_code = st.text_input("Course Code")
        course_name = st.text_input("Course Name")
        assignment_marks = st.number_input(
            "Assignment Marks",
            min_value=0,
            max_value=100,
            step=1
        )

        cgpa = st.number_input(
            "CGPA",
            min_value=0.0,
            max_value=10.0,
            step=0.01
        )

    submitted = st.form_submit_button(
        "Register Student"
    )

    if submitted:

        if not all([
            roll_no.strip(),
            name.strip(),
            department.strip(),
            batch.strip(),
            section.strip(),
            course_code.strip(),
            course_name.strip()
        ]):
            st.error("Please fill in all required fields.")

        else:

            student_data = (
                roll_no.strip(),
                name.strip(),
                department.strip(),
                batch.strip(),
                int(semester),
                section.strip(),
                course_code.strip(),
                course_name.strip(),
                int(assignment_marks),
                float(cgpa)
            )

            success, message = insert_student(student_data)

            if success:
                st.success(message)
            else:
                st.error(message)


# -----------------------------------
# DISPLAY STUDENT RECORDS
# -----------------------------------

st.divider()

st.header("Student Database")

try:

    df = fetch_students()

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.write("Total Students:", len(df))

    # -----------------------------------
    # EXPORT CSV
    # -----------------------------------

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv_data,
        file_name="student_records.csv",
        mime="text/csv"
    )

    # -----------------------------------
    # EXPORT JSON
    # -----------------------------------

    json_data = df.to_json(
        orient="records",
        indent=4
    )

    st.download_button(
        label="Download JSON",
        data=json_data,
        file_name="student_records.json",
        mime="application/json"
    )

except Exception as e:

    st.error("Unable to retrieve student records.")
    st.error(str(e))
