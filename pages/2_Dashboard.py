import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# Headline numbers
c1, c2, c3 = st.columns(3)

c1.metric("Total repositories", len(df)) #counts number of repositores
c2.metric("Total stars", df["stars"].sum()) #adds the sum of the repositories 
c3.metric("Total forks", df["total_forks"].sum())

#This part shows the number of repos/programming language 

st.subheader("Most popular programming languages")
language_counts = df["language"].value_counts().head(10) #displays top 10 languages 
st.bar_chart(language_counts)

#Repository data table 
st.subheader("Explore repositories")

st.dataframe(
    df[["full_name", "language", "stars", "total_forks", "total_open_issues"]],
    use_container_width=True,
    hide_index=True
)
# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))