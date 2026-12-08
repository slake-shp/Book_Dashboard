import sqlite3
import pandas as pd
import streamlit as st

# Connect to database

conn = sqlite3.connect(
    "data/books.db",
    check_same_thread=False
)

st.title("📚 Book Database")

# Read table

df = pd.read_sql_query(
    """
    SELECT *
    FROM books
    """,
    conn
)

# Show results

st.dataframe(df)