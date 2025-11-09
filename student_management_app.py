import streamlit as st
import mysql.connector
import pandas as pd

# ---------------- DATABASE CONNECTION ----------------
def create_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",              # change if needed
        password="Aayush1234@5",  # your MySQL password
        database="student_management"
    )

# ---------------- CREATE TABLE IF NOT EXISTS ----------------
def create_table():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id VARCHAR(20) PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            age INT NOT NULL,
            gender ENUM('Male','Female','Other'),
            course VARCHAR(100),
            marks INT
        )
    """)
    conn.commit()
    conn.close()

create_table()

# ---------------- CRUD OPERATIONS ----------------
def add_student(student_id, name, age, gender, course, marks):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO students (student_id, name, age, gender, course, marks)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (student_id, name, age, gender, course, marks))
    conn.commit()
    conn.close()

def view_students():
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    conn.close()
    return data

def search_students(keyword, gender_filter):
    conn = create_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM students WHERE (name LIKE %s OR student_id LIKE %s OR course LIKE %s)"
    params = [f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"]

    if gender_filter != "All":
        query += " AND gender = %s"
        params.append(gender_filter)

    cursor.execute(query, params)
    data = cursor.fetchall()
    conn.close()
    return data

def update_student(student_id, name, age, gender, course, marks):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE students 
        SET name=%s, age=%s, gender=%s, course=%s, marks=%s 
        WHERE student_id=%s
    """, (name, age, gender, course, marks, student_id))
    conn.commit()
    conn.close()

def delete_student(student_id):
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE student_id=%s", (student_id,))
    conn.commit()
    conn.close()

# ---------------- STREAMLIT UI ----------------
st.title("🎓 Student Management System")

menu = [
    "Add Student",
    "View Students",
    "Search / Filter Students",
    "Update Student",
    "Delete Student"
]
choice = st.sidebar.selectbox("Menu", menu)

# ADD STUDENT
if choice == "Add Student":
    st.subheader("➕ Add New Student")
    student_id = st.text_input("Student ID (e.g., STU001)")
    name = st.text_input("Name")
    age = st.number_input("Age", min_value=1, max_value=120, step=1)
    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    course = st.text_input("Course")
    marks = st.number_input("Marks", min_value=0, max_value=100, step=1)

    if st.button("Add Student"):
        add_student(student_id, name, age, gender, course, marks)
        st.success(f"✅ Student {name} (ID: {student_id}) added successfully!")

# VIEW STUDENTS
elif choice == "View Students":
    st.subheader("📋 All Students")
    data = view_students()
    if data:
        df = pd.DataFrame(data, columns=["Student ID", "Name", "Age", "Gender", "Course", "Marks"])
        st.dataframe(df)
    else:
        st.info("No student records found yet.")

# SEARCH / FILTER STUDENTS
elif choice == "Search / Filter Students":
    st.subheader("🔍 Search and Filter Students")
    keyword = st.text_input("Enter Name, Student ID or Course to Search")
    gender_filter = st.selectbox("Filter by Gender", ["All", "Male", "Female", "Other"])

    if st.button("Search"):
        results = search_students(keyword, gender_filter)
        if results:
            df = pd.DataFrame(results, columns=["Student ID", "Name", "Age", "Gender", "Course", "Marks"])
            st.dataframe(df)
        else:
            st.warning("⚠️ No students found matching your search.")

# UPDATE STUDENT
elif choice == "Update Student":
    st.subheader("✏️ Update Student Information")
    student_id = st.text_input("Enter Student ID to Update")
    name = st.text_input("New Name")
    age = st.number_input("New Age", min_value=1, max_value=120, step=1)
    gender = st.selectbox("New Gender", ["Male", "Female", "Other"])
    course = st.text_input("New Course")
    marks = st.number_input("New Marks", min_value=0, max_value=100, step=1)

    if st.button("Update"):
        update_student(student_id, name, age, gender, course, marks)
        st.success(f"✅ Student ID {student_id} updated successfully!")

# DELETE STUDENT
elif choice == "Delete Student":
    st.subheader("🗑️ Delete Student Record")
    student_id = st.text_input("Enter Student ID to Delete")

    if st.button("Delete Student"):
        delete_student(student_id)
        st.warning(f"⚠️ Student with ID {student_id} deleted successfully!")
