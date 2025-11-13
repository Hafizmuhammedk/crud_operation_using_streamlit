import streamlit as st
import sqlite3
import pandas as pd
import re


def create_connection():
    conn = sqlite3.connect('students.db')
    return conn


def init_db():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            course TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


def add_student(name: str, age: int, gender, course):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO students (name , age, gender, course)
        VALUES (?, ?, ?, ?)
    ''', (name, age, gender, course))
    conn.commit()
    conn.close()


def get_all_students():
    conn = create_connection()
    df = pd.read_sql('SELECT * FROM students', conn)
    conn.close()
    return df


def update_student(student_id, name: str, age: int, gender, course):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE students
        SET name = ?, age = ?, gender = ?, course = ?
        WHERE id = ?
    ''', (name, age, gender, course, student_id))
    conn.commit()
    conn.close()


def delete_student(student_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM students WHERE id = ?', (student_id,))
    conn.commit()
    conn.close()


def main():
    st.set_page_config(page_title="Student Management System", page_icon="🎓",
                       layout="wide")
    st.title("Student Management System")
    init_db()
    tab1, tab2, tab3, tab4 = st.tabs(["Add Student",
                                      "View Students",
                                      "Update Student",
                                      "Delete Student"])
    with tab1:
        st.header("Add New Student")
        with st.form("add_form"):
            name = st.text_input("Name")
            if name:
                if re.fullmatch(r"[A-Za-z\s]+", name):
                    st.success("Valid input!")
                else:
                    st.error("Only letters are allowed.")
            age = st.number_input("Age", min_value=5, max_value=100, step=1)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            course = st.text_input("Course")
            submit = st.form_submit_button("Add Student")
            if submit:
                name = name.strip()
                course = course.strip()
                if not name or not course:
                    st.error("Please fill in all fields.")
                elif not re.fullmatch(r"[A-Za-z\s]+", name):
                    st.error("Name must contain only letters and spaces.")
                else:
                    add_student(name, age, gender, course)
                    st.success(f"Student {name} added successfully!")

    with tab2:
        st.header("All Students")
        df = get_all_students()
        if not df.empty:
            st.dataframe(df, use_container_width=True)

            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="Download as CSV",
                data=csv,
                file_name='students.csv',
                mime='text/csv',
            )
        else:
            st.info("No students found in the database.")
    with tab3:
        st.header("Update Student Information")
        df = get_all_students()

        if not df.empty:
            student_ids = df['id'].tolist()
            selected_id = st.selectbox("Select Student ID to Update",
                                       student_ids)
            student = df[df['id'] == selected_id].iloc[0]
            with st.form("update_form"):
                name = st.text_input("Name", value=str(student['name']))
                age = st.number_input("Age", min_value=5, max_value=100,
                                      value=int(student['age']))
                gender = st.selectbox("Gender", ["Male", "Female", "Other"],
                                      index=["Male", "Female", "Other"].index(
                                          student['gender']))
                course = st.text_input("Course", value=student['course'])
                update = st.form_submit_button("Update Student")
                if update:
                    update_student(selected_id, name, age, gender, course)
                    st.success(
                        f"Student ID {selected_id} updated successfully!")
                    st.rerun()
        else:
            st.info("No students available to update.")
    with tab4:
        st.header("Delete Student")
        df = get_all_students()

        if not df.empty:
            st.dataframe(df, use_container_width=True)
            student_id = st.number_input("Enter Student ID to Delete",
                                         min_value=1, step=1)

            if st.button("Delete Student", type="primary"):
                if student_id in df['id'].values:
                    delete_student(student_id)
                    st.success(
                        f"Student ID {student_id} deleted successfully!")
                    st.rerun()
                else:
                    st.error("Student ID not found.")
        else:
            st.info("No students available to delete.")


if __name__ == "__main__":
    main()
