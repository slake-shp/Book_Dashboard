import sqlite3
import pandas as pd
import streamlit as st

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Book Database",
    page_icon="📚",
    layout="wide",
)

# --------------------------------------------------
# DATABASE
# --------------------------------------------------

conn = sqlite3.connect(
    "data/books.db",
    check_same_thread=False
)

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("📚 Book Database")

page = st.sidebar.radio(
    "Navigation",
    [
        "Library",
        "Statistics",
        "About"
    ]
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

df = pd.read_sql_query(
    """
    SELECT *
    FROM books
    ORDER BY title
    """,
    conn
)

# --------------------------------------------------
# LIBRARY PAGE
# --------------------------------------------------

if page == "Library":

    st.title("📚 My Library")

    st.write(
        "Books currently stored in the database."
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# STATISTICS PAGE
# --------------------------------------------------

elif page == "Statistics":

    st.title("📊 Statistics")

    total_books = len(df)

    st.metric(
        "Total Books",
        total_books
    )

    if not df.empty:

        average_rating = round(
            df["my_rating"].mean(),
            1
        )

        st.metric(
            "Average Rating",
            average_rating
        )

# --------------------------------------------------
# ABOUT PAGE
# --------------------------------------------------

elif page == "About":

    st.title("ℹ️ About")

    st.write(
        """
        This is Version 3 of the Book Dashboard.

        Has included:

        - SQLite database connection

        - Sidebar navigation

        - Library view

        - Basic statistics (number of books in database and average rating)
        """
    )