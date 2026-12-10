import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import random


CSV_PATH = '/home/aditya/MCA/EXAM/Pyprogramming ETE/StudentPerformanceFactors.csv'
DB_PATH = '/home/aditya/MCA/EXAM/Pyprogramming ETE/student_performance.db'

data = pd.read_csv(CSV_PATH)
data.columns = data.columns.str.strip().str.lower()

# create a new student ID
def generate_student_id(existing_ids):
    new_id = random.randint(1000, 999999)
    while new_id in existing_ids:
        new_id = random.randint(1000, 999999)
    return new_id

#create the SQLite database and table
def create_database_and_table():
    
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS students (
                        studentID INTEGER PRIMARY KEY,
                        gender TEXT NOT NULL,
                        age INTEGER,
                        hours_studied REAL NOT NULL,
                        attendance REAL NOT NULL,
                        exam_score REAL NOT NULL,
                        parental_involvement TEXT,
                        access_to_resources TEXT,
                        motivation_level TEXT
                    )''')
        conn.commit()
    except sqlite3.Error as e:
        print(e)
    finally:
        if conn:
            conn.close()

#inserting data in sqite 
def insert_data_into_table(df):

    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        for index, row in df.iterrows():
            c.execute('''INSERT INTO students (studentID, gender, age, hours_studied, attendance,
            exam_score, parental_involvement, access_to_resources, motivation_level)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                        (row['studentID'], row['gender'], row.get('age'), row['hours_studied'],
                        row['attendance'], row['exam_score'],
                        row.get('parental_involvement'), row.get('access_to_resources'),
                        row.get('motivation_level')))
        conn.commit()
    except sqlite3.Error as e:
        print(e)
    finally:
        if conn:
            conn.close()

create_database_and_table()

# Insert CSV data 
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute("SELECT COUNT(*) FROM students")
row_count = c.fetchone()[0]
conn.close()

if row_count == 0:
    used_ids = set()
    student_ids = []
    for i in range(len(data)):
        sid = generate_student_id(used_ids)
        used_ids.add(sid)
        student_ids.append(sid)
    data['studentID'] = student_ids

    
    insert_data_into_table(data)


st.title("Student Performance Analytics and Management System")

# Load data from the database
def load_data_from_db():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM students", conn)
    conn.close()
    return df

# Display first 10 student records
st.subheader("First 10 Student Records")
df = load_data_from_db()
st.dataframe(df.head(10))

# Display dataset information
st.subheader("Dataset Information")
st.write("Shape:", df.shape)
st.dataframe(df.dtypes.astype(str))

# Handle missing values
st.subheader("Handling Missing Values")
st.write(df.isnull().sum())

# Calculate statistics
exam_scores = df['exam_score']
hours_studied = df['hours_studied']
mean_exam_score = np.mean(exam_scores)
median_exam_score = np.median(exam_scores)
std_dev_exam_score = np.std(exam_scores)
min_hours_studied = np.min(hours_studied)
max_hours_studied = np.max(hours_studied)
count_above_80 = df[df['exam_score'] > 80].shape[0]

# Display statistics
st.subheader("Statistics")
st.write(f"Mean Exam Score: {mean_exam_score}")
st.write(f"Median Exam Score: {median_exam_score}")
st.write(f"Standard Deviation of Exam Score: {std_dev_exam_score}")
st.write(f"Minimum Hours Studied: {min_hours_studied}")
st.write(f"Maximum Hours Studied: {max_hours_studied}")
st.write(f"Number of Students Scoring Above 80: {count_above_80}")

# Create new columns
df['study_efficiency'] = df['exam_score'] / df['hours_studied']
df['performance_category'] = np.where(df['exam_score'] >= 80, 'excellent',
                                        np.where(df['exam_score'] >= 60, 'good', 'needs improvement'))

# Data exploration and visualization
st.subheader("Data Exploration and Visualization")

# Overall student statistics
st.subheader("Overall Student Statistics")
overall_stats = df.describe()
st.dataframe(overall_stats)

# Interactive filters
st.subheader("Interactive Filters")
gender_filter = st.selectbox("Select Gender", df['gender'].unique())
parental_involvement_filter = st.selectbox("Select Parental Involvement",
df['parental_involvement'].unique())
access_to_resources_filter = st.selectbox("Select Access to Resources",
df['access_to_resources'].unique())
motivation_level_filter = st.selectbox("Select Motivation Level", df['motivation_level'].unique())

# Filter data
filtered_df = df[(df['gender'] == gender_filter) &
                    (df['parental_involvement'] == parental_involvement_filter) &
                    (df['access_to_resources'] == access_to_resources_filter) &
                    (df['motivation_level'] == motivation_level_filter)]

# Bar chart
st.subheader("Bar Chart: Average Exam Score by Gender")
gender_avg_exam_score = filtered_df.groupby('gender')['exam_score'].mean().reset_index()
st.bar_chart(gender_avg_exam_score, x='gender', y='exam_score')


# Comparative summary table
st.subheader("Comparative Summary Table: Average Exam Scores by Parental Involvement")
parental_involvement_avg_exam_score = filtered_df.groupby('parental_involvement')['exam_score'].mean().reset_index()
st.dataframe(parental_involvement_avg_exam_score)

# Download filtered student records as CSV
st.subheader("Download Filtered Student Records")
csv_data = filtered_df.to_csv(index=False)
st.download_button("Download CSV", data=csv_data, file_name="filtered_students.csv")

# CRUD operations
st.title("CRUD Operations")
st.subheader("Create: Add a new student record")
new_student_info = {
    'gender': st.selectbox("Gender", df['gender'].unique()),
    'age': st.number_input("Age", min_value=1, max_value=100),
    'hours_studied': st.number_input("Hours Studied", min_value=0),
    'attendance': st.number_input("attendance", min_value=0, max_value=100),
    'exam_score': st.number_input("Exam Score", min_value=0, max_value=100)
}

if st.button("Add Student"):
    new_student_id = generate_student_id(set(df['studentID']))
    new_student_info['studentID'] = new_student_id
    insert_data_into_table(pd.DataFrame([new_student_info]))
    st.success(f"Student added with ID: {new_student_id}")

# Read:
st.subheader("Read: Display student records")
df_read = load_data_from_db()
read_records = st.checkbox("Show all records")
if read_records:
    st.dataframe(df_read)

# Update
st.subheader("Update: Modify student details")
update_id = st.number_input("Student ID to Update", min_value=1)
matching_genders = df_read[df_read['studentID'] == update_id]['gender'].unique()
gender_options = matching_genders if len(matching_genders) > 0 else df_read['gender'].unique()
updated_info = {
    'gender': st.selectbox("Gender", gender_options, key="update_gender"),
    'age': st.number_input("Age", min_value=1, max_value=100, key="update_age"),
    'hours_studied': st.number_input("Hours Studied", min_value=0, key="update_hours"),
    'attendance': st.number_input("attendance", min_value=0, max_value=100, key="update_attendance"),
    'exam_score': st.number_input("Exam Score", min_value=0, max_value=100, key="update_exam_score")
}

if st.button("Update Student"):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''UPDATE students SET gender = ?, age = ?, hours_studied = ?, attendance = ?,
exam_score = ? WHERE studentID = ?''',
                    (updated_info['gender'], updated_info['age'], updated_info['hours_studied'],
                    updated_info['attendance'], updated_info['exam_score'], update_id))
    conn.commit()
    conn.close()
    st.success("Student updated successfully")

#Delete recordd
st.subheader("Delete: Delete a student record")
delete_id = st.number_input("Student ID to Delete", min_value=1)
if st.button("Delete Student"):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM students WHERE studentID = ?', (delete_id,))
    conn.commit()
    conn.close()
    st.success("Student deleted successfully")

# Search facility
st.title("Search Facility")
search_id = st.number_input("Student ID to Search", min_value=1)
if st.button("Search Student"):
    df_search = df_read[df_read['studentID'] == search_id]
    st.dataframe(df_search)
