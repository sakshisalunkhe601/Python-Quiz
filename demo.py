
import streamlit as st
import pandas as pd
import numpy as np

# INTERMEDIATE STREAMLIT FUNCTIONS
st.set_page_config(page_title="Streamlit Components", page_icon="📊", layout="wide")

st.title("Streamlit Layout, Data and Charts")

# 1. Sidebar
st.sidebar.title("Dashboard Filters")
selected_department = st.sidebar.selectbox(
    "Select department",
    ["All", "Data Science", "Python", "SQL"]
)
show_data = st.sidebar.checkbox("Show complete dataset")

# 2. Columns and metrics
st.header("KPI Metrics")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Learners", 120, delta=8)

with col2:
    st.metric("Average Score", "78%", delta="4%")

with col3:
    st.metric("Completed Tasks", 95, delta=12)

# 3. Tabs
tab1, tab2, tab3 = st.tabs(["Learner Data", "Charts", "About"])

# Sample DataFrame
data = {
    "Name": ["Aarav", "Riya", "Ishaan", "Sneha", "Kabir"],
    "Department": ["Data Science", "Python", "SQL", "Data Science", "Python"],
    "Python": [85, 90, 72, 88, 76],
    "SQL": [80, 75, 92, 86, 70],
    "Attendance": [90, 95, 82, 88, 78]
}
df = pd.DataFrame(data)
df["Average"] = df[["Python", "SQL"]].mean(axis=1)

with tab1:
    st.subheader("Learner Records")

    if selected_department == "All":
        filtered_df = df
    else:
        filtered_df = df[df["Department"] == selected_department]

    st.dataframe(filtered_df, use_container_width=True)

    st.subheader("Simple Table")
    st.table(filtered_df.head(3))

    st.subheader("Data Editor")
    edited_df = st.data_editor(filtered_df, use_container_width=True)

    if show_data:
        st.write("Dataset shape:", df.shape)
        st.write("Column names:", list(df.columns))
        st.write("Summary statistics:")
        st.dataframe(df.describe())

with tab2:
    st.subheader("Charts")

    st.write("Average marks by learner")
    st.bar_chart(df.set_index("Name")[["Average"]])

    st.write("Python and SQL score comparison")
    st.line_chart(df.set_index("Name")[["Python", "SQL"]])

    st.write("Attendance vs Average score")
    st.scatter_chart(df, x="Attendance", y="Average")

    st.write("Department-wise learner count")
    department_count = df["Department"].value_counts()
    st.bar_chart(department_count)

with tab3:
    st.subheader("About This Dashboard")
    st.write("This sample demonstrates Streamlit layout, data display, metrics, and charts.")
    with st.expander("View more details"):
        st.write("The data in this application is created inside the Python file.")

# 4. Forms
st.header("Form Example")
with st.form("learner_form"):
    learner_name = st.text_input("Learner name")
    learner_email = st.text_input("Email")
    course = st.selectbox("Course", ["Python", "SQL", "Data Science"])
    submitted = st.form_submit_button("Register")

if submitted:
    if learner_name.strip() and learner_email.strip():
        st.success(f"Registration received for {learner_name} ({course}).")
    else:
        st.warning("Please enter both learner name and email.")

# 5. Session state and counters
st.header("Session State Example")

if "count" not in st.session_state:
    st.session_state.count = 0

col_a, col_b = st.columns(2)

with col_a:
    if st.button("Increase Counter"):
        st.session_state.count += 1

with col_b:
    if st.button("Reset Counter"):
        st.session_state.count = 0

st.write("Current count:", st.session_state.count)

# 6. Download button
csv_data = df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Learner Data as CSV",
    data=csv_data,
    file_name="learner_data.csv",
    mime="text/csv"
)

# 7. Progress and status
st.header("Progress and Status")
progress_value = st.slider("Select progress percentage", 0, 100, 65)
st.progress(progress_value)
st.write(f"Progress: {progress_value}%")

# 8. Container
with st.container(border=True):
    st.subheader("Container Example")
    st.write("A container groups related Streamlit elements together.")
    st.button("Sample Button Inside Container")