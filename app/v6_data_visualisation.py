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
                "This book already exists."
            )

# --------------------------------------------------
# LIBRARY
# --------------------------------------------------

elif page == "Library":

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
# STATISTICS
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

    # ------------------------------
    # KPI ROW
    # ------------------------------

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

    # ------------------------------
    # CHARTS
    # ------------------------------

    if not df.empty:

        st.divider()

        # ----------------------------------
        # BOOKS BY GENRE
        # ----------------------------------

        genre_counts = (
            df.groupby("genre")
            .size()
            .reset_index(name="books")
        )

        fig_genres = px.bar(
            genre_counts,
            x="genre",
            y="books",
            title="Books by Genre"
        )

        st.plotly_chart(
            fig_genres,
            use_container_width=True
        )

        # ----------------------------------
        # RATING DISTRIBUTION
        # ----------------------------------

        fig_ratings = px.histogram(
            df,
            x="my_rating",
            nbins=5,
            title="Rating Distribution"
        )

        st.plotly_chart(
            fig_ratings,
            use_container_width=True
        )

        # ----------------------------------
        # AVERAGE RATING BY GENRE
        # ----------------------------------

        genre_ratings = (
            df.groupby("genre")["my_rating"]
            .mean()
            .reset_index()
        )

        fig_genre_rating = px.bar(
            genre_ratings,
            x="genre",
            y="my_rating",
            title="Average Rating by Genre"
        )

        st.plotly_chart(
            fig_genre_rating,
            use_container_width=True
        )

        # ----------------------------------
        # READING TIMELINE
        # ----------------------------------

        timeline_df = df.copy()

        timeline_df["read_finish_date"] = pd.to_datetime(
            timeline_df["read_finish_date"],
            errors="coerce"
        )

        timeline_df = timeline_df.dropna(
            subset=["read_finish_date"]
        )

        if not timeline_df.empty:

            yearly_books = (
                timeline_df
                .groupby(
                    timeline_df[
                        "read_finish_date"
                    ].dt.year
                )
                .size()
                .reset_index(name="books")
            )

            fig_timeline = px.line(
                yearly_books,
                x="read_finish_date",
                y="books",
                markers=True,
                title="Books Read by Year"
            )

            st.plotly_chart(
                fig_timeline,
                use_container_width=True
            )

# --------------------------------------------------
# ABOUT
# --------------------------------------------------

elif page == "About":

    st.title("ℹ️ About")

    st.write(
        """
        Version 6

        New features:

        - Reading KPIs

        - Books by genre chart

        - Rating distribution chart

        - Average rating by genre

        - Reading timeline

        - Interactive Plotly visualisations
        """
    )