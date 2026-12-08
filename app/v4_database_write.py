import sqlite3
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

conn = sqlite3.connect(
    "data/books.db",
    check_same_thread=False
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

df = load_books()

# --------------------------------------------------
# LIBRARY
# --------------------------------------------------

if page == "Library":

    st.title("📚 My Library")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# ADD BOOK
# --------------------------------------------------

elif page == "Add Book":

    st.title("➕ Add Book")

    title = st.text_input("Book Title")

    author = st.text_input("Author")

    genre = st.text_input("Genre")

    pages = st.number_input(
        "Pages",
        min_value=1,
        value=300
    )

    rating = st.slider(
        "My Rating",
        min_value=1,
        max_value=5,
        value=3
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

        if not title:

            st.error(
                "Please enter a title."
            )

        elif not author:

            st.error(
                "Please enter an author."
            )

        else:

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
                        finish_date
                    )
                )

                conn.commit()

                st.success(
                    f"✅ Added '{title}'"
                )

            except sqlite3.IntegrityError:

                st.error(
                    "Book already exists."
                )

# --------------------------------------------------
# STATISTICS
# --------------------------------------------------

elif page == "Statistics":

    st.title("📊 Statistics")

    total_books = len(df)

    st.metric(
        "Books",
        total_books
    )

    if not df.empty:

        avg_rating = round(
            df["my_rating"].mean(),
            1
        )

        st.metric(
            "Average Rating",
            avg_rating
        )

# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif page == "About":

    st.title("ℹ️ About")

    st.write(
        """
        Version 4

        Features:

        - SQLite database

        - Read books

        - Write books

        - Sidebar navigation

        - Basic statistics (number of books in database and average rating)
        """
    )