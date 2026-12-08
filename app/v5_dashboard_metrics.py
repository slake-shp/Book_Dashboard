import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Book Dashboard",
    page_icon="📚",
    layout="wide",
)

# --------------------------------------------------
# DATABASE
# --------------------------------------------------

db_path = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "books.db"
)

conn = sqlite3.connect(
    db_path,
    check_same_thread=False,
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

def load_books():

    return pd.read_sql_query(
        """
        SELECT *
        FROM books
        ORDER BY book_id DESC
        """,
        conn
    )

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("📚 Book Dashboard")

page = st.sidebar.radio(
    "Navigation",
    [
        "Library",
        "Add Book",
        "Statistics",
        "About"
    ]
)

# --------------------------------------------------
# ADD BOOK PAGE
# --------------------------------------------------

if page == "Add Book":

    st.title("➕ Add Book")

    title = st.text_input("Title")

    author = st.text_input("Author")

    genre = st.text_input("Genre")

    pages = st.number_input(
        "Pages",
        min_value=1,
        value=300
    )

    rating = st.slider(
        "My Rating",
        1,
        5,
        3
    )

    status = st.selectbox(
        "Status",
        [
            "Wishlist",
            "Reading",
            "Finished",
            "DNF"
        ]
    )

    finish_date = st.date_input(
        "Finish Date"
    )

    if st.button("Add Book"):

        try:

            conn.execute(
                """
                INSERT INTO books (
                    title,
                    author,
                    genre,
                    pages,
                    my_rating,
                    status,
                    read_finish_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    author,
                    genre,
                    pages,
                    rating,
                    status,
                    finish_date,
                ),
            )

            conn.commit()

            st.success(
                f"Added '{title}'"
            )

        except sqlite3.IntegrityError:

            st.error(
                "This book already exists."
            )

# --------------------------------------------------
# LOAD DATAFRAME
# --------------------------------------------------

df = load_books()

# --------------------------------------------------
# LIBRARY PAGE
# --------------------------------------------------

if page == "Library":

    st.title("📚 My Library")

    if not df.empty:

        st.dataframe(
            df[
                [
                    "title",
                    "author",
                    "genre",
                    "pages",
                    "my_rating",
                    "status",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info(
            "No books added yet."
        )

# --------------------------------------------------
# STATISTICS PAGE
# --------------------------------------------------

elif page == "Statistics":

    st.title("📊 Reading Statistics")

    books_read = len(
        df[df["status"] == "Finished"]
    )

    average_rating = (
        round(
            df["my_rating"].mean(),
            1,
        )
        if not df.empty
        else 0
    )

    total_pages = (
        int(
            df[
                df["status"] == "Finished"
            ]["pages"].sum()
        )
        if not df.empty
        else 0
    )

    genre_count = (
        df["genre"].nunique()
        if not df.empty
        else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Books Read",
        books_read,
    )

    col2.metric(
        "Average Rating",
        average_rating,
    )

    col3.metric(
        "Pages Read",
        f"{total_pages:,}",
    )

    col4.metric(
        "Genres Read",
        genre_count,
    )