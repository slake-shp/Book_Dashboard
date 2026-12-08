import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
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

df = load_books()

# --------------------------------------------------
# SIDEBAR NAVIGATION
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
# ADD BOOK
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

            st.rerun()

        except sqlite3.IntegrityError:

            st.error(
                "Book already exists."
            )

# --------------------------------------------------
# LIBRARY PAGE
# --------------------------------------------------

elif page == "Library":

    st.title("📚 Library Explorer")

    if not df.empty:

        # --------------------------
        # SEARCH
        # --------------------------

        search = st.text_input(
            "🔍 Search by title or author"
        )

        filtered_df = df.copy()

        if search:

            filtered_df = filtered_df[
                filtered_df["title"]
                .str.contains(
                    search,
                    case=False,
                    na=False
                )
                |
                filtered_df["author"]
                .str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        # --------------------------
        # FILTERS
        # --------------------------

        col1, col2, col3 = st.columns(3)

        with col1:

            genres = sorted(
                filtered_df["genre"]
                .dropna()
                .unique()
            )

            selected_genre = st.selectbox(
                "Genre",
                ["All"] + list(genres)
            )

        with col2:

            statuses = [
                "All",
                "Wishlist",
                "Reading",
                "Finished",
                "DNF"
            ]

            selected_status = st.selectbox(
                "Status",
                statuses
            )

        with col3:

            sort_by = st.selectbox(
                "Sort By",
                [
                    "Title",
                    "Author",
                    "Pages",
                    "Rating"
                ]
            )

        # --------------------------
        # APPLY FILTERS
        # --------------------------

        if selected_genre != "All":

            filtered_df = filtered_df[
                filtered_df["genre"]
                == selected_genre
            ]

        if selected_status != "All":

            filtered_df = filtered_df[
                filtered_df["status"]
                == selected_status
            ]

        # --------------------------
        # SORT
        # --------------------------

        if sort_by == "Title":

            filtered_df = filtered_df.sort_values(
                "title"
            )

        elif sort_by == "Author":

            filtered_df = filtered_df.sort_values(
                "author"
            )

        elif sort_by == "Pages":

            filtered_df = filtered_df.sort_values(
                "pages",
                ascending=False
            )

        elif sort_by == "Rating":

            filtered_df = filtered_df.sort_values(
                "my_rating",
                ascending=False
            )

        # --------------------------
        # RESULTS
        # --------------------------

        st.write(
            f"Showing {len(filtered_df)} books"
        )

        st.dataframe(
            filtered_df[
                [
                    "title",
                    "author",
                    "genre",
                    "pages",
                    "my_rating",
                    "status",
                    "read_finish_date",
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

    col1.metric("Books Read", books_read)
    col2.metric("Average Rating", average_rating)
    col3.metric(
        "Pages Read",
        f"{total_pages:,}"
    )
    col4.metric(
        "Genres Read",
        genre_count
    )

    if not df.empty:

        st.divider()

        genre_counts = (
            df.groupby("genre")
            .size()
            .reset_index(name="books")
        )

        fig = px.bar(
            genre_counts,
            x="genre",
            y="books",
            title="Books by Genre"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif page == "About":

    st.title("ℹ️ About")

    st.write(
        """
        Version 7

        New features:

        - Search library

        - Filter by genre

        - Filter by status

        - Sort books

        - Interactive catalogue

        - Reading analytics
        """
    )