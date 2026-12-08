
import sqlite3
from pathlib import Path

import pandas as pd
import requests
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
# OPEN LIBRARY LOOKUP
# --------------------------------------------------

def get_book_metadata(title, author):

    try:

        url = "https://openlibrary.org/search.json"

        # Try title AND author first
        response = requests.get(
            url,
            params={
                "title": title.strip(),
                "author": author.strip(),
                "limit": 10,
                "fields": "title,author_name,subject,number_of_pages_median",
            },
            timeout=15,
        )

        response.raise_for_status()

        docs = response.json().get("docs", [])

        # If no results, try title only
        if not docs:

            response = requests.get(
                url,
                params={
                    "title": title.strip(),
                    "limit": 10,
                    "fields": "title,author_name,subject,number_of_pages_median",
                },
                timeout=15,
            )

            response.raise_for_status()

            docs = response.json().get("docs", [])

        if not docs:
            return None

        # Find the best result with available metadata
        for book in docs:

            subjects = book.get("subject") or []

            pages = book.get(
                "number_of_pages_median"
            )

            genre = (
                subjects[0]
                if subjects
                else ""
            )

            if genre or pages:

                return {
                    "genre": genre,
                    "pages": int(pages) if pages else 300,
                }

        # A matching result exists, but metadata is incomplete
        return {
            "genre": "",
            "pages": 300,
        }

    except requests.RequestException as e:

        st.error(
            f"Open Library connection error: {e}"
        )

        return None

    except (ValueError, TypeError):

        return None

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "metadata": None,
    "title": "",
    "author": "",
    "genre": "",
    "pages": 300,
    "rating": 3,
    "status": "Wishlist",
    "finish_date": None,
    "form_message": None,
    "form_error": None,
}

for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.title("📚 My Reading Dashboard")

st.caption(
    "V10 • Editable Open Library Metadata"
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header("📖 Add Book")

    # BOOK TITLE
    title = st.text_input(
        "Title",
        key="title",
    )

    # BOOK AUTHOR
    author = st.text_input(
        "Author",
        key="author",
    )

    st.divider()

    # METADATA LOOKUP
    if st.button(
        "🔎 Lookup Metadata",
        use_container_width=True,
    ):

        if not title.strip() or not author.strip():

            st.session_state.form_error = (
                "Please enter both title and author."
            )

            st.session_state.form_message = None

        else:

            with st.spinner(
                "Searching Open Library..."
            ):

                metadata = get_book_metadata(
                    title.strip(),
                    author.strip(),
                )

            if metadata:

                st.session_state.metadata = metadata

                st.session_state.genre = (
                    metadata["genre"] or ""
                )

                st.session_state.pages = int(
                    metadata["pages"] or 300
                )

                st.session_state.form_error = None

                st.session_state.form_message = (
                    "Metadata found! "
                    "You can edit the information below."
                )

            else:

                st.session_state.metadata = None

                st.session_state.form_error = (
                    "No metadata found. "
                    "Please enter the information manually."
                )

                st.session_state.form_message = None

    # LOOKUP FEEDBACK
    if st.session_state.form_message:

        st.success(
            st.session_state.form_message
        )

    if st.session_state.form_error:

        st.warning(
            st.session_state.form_error
        )

    # METADATA INFORMATION
    if st.session_state.metadata:

        st.info(
            "Open Library metadata loaded. "
            "You can edit Genre and Pages before saving."
        )

    st.divider()

    # EDITABLE GENRE
    genre = st.text_input(
        "Genre",
        key="genre",
    )

    # EDITABLE PAGE COUNT
    pages = st.number_input(
        "Pages",
        min_value=1,
        step=1,
        key="pages",
    )

    # PERSONAL RATING
    rating = st.slider(
        "My Rating",
        min_value=1,
        max_value=5,
        key="rating",
    )

    # READING STATUS
    status = st.selectbox(
        "Status",
        [
            "Wishlist",
            "Reading",
            "Finished",
            "DNF",
        ],
        key="status",
    )

    # FINISH DATE
    finish_date = st.date_input(
        "Finish Date",
        key="finish_date",
    )

    st.divider()

    # ADD BOOK BUTTON
    add_book = st.button(
        "➕ Add Book",
        use_container_width=True,
        type="primary",
    )


# --------------------------------------------------
# ADD BOOK
# --------------------------------------------------

if add_book:

    if not title.strip():

        st.session_state.form_error = (
            "Please enter a book title."
        )

    elif not author.strip():

        st.session_state.form_error = (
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
                    title.strip(),
                    author.strip(),
                    genre.strip(),
                    int(pages),
                    rating,
                    status,
                    (
                        finish_date
                        if status == "Finished"
                        else None
                    ),
                ),
            )

            conn.commit()

            # RESET FORM
            st.session_state.metadata = None

            st.session_state.title = ""
            st.session_state.author = ""
            st.session_state.genre = ""

            st.session_state.pages = 300
            st.session_state.rating = 3

            st.session_state.status = "Wishlist"
            st.session_state.finish_date = None

            st.session_state.form_error = None

            st.session_state.form_message = None

            st.session_state.book_added_message = (
                f"✅ Added '{title}' successfully!"
            )

            st.rerun()

        except sqlite3.IntegrityError:

            st.session_state.form_error = (
                "This book already exists."
            )

            st.rerun()


# --------------------------------------------------
# SUCCESS MESSAGE
# --------------------------------------------------

if "book_added_message" in st.session_state:

    st.success(
        st.session_state.book_added_message
    )

    del st.session_state.book_added_message


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

df = pd.read_sql_query(
    """
    SELECT *
    FROM books
    ORDER BY book_id DESC
    """,
    conn,
)


# --------------------------------------------------
# KPI SECTION
# --------------------------------------------------

finished_books = df[
    df["status"] == "Finished"
]

books_read = len(
    finished_books
)

avg_rating = (
    round(
        finished_books["my_rating"].mean(),
        1,
    )
    if not finished_books.empty
    else 0
)

total_pages = (
    int(
        finished_books["pages"]
        .fillna(0)
        .sum()
    )
    if not finished_books.empty
    else 0
)

genre_count = (
    finished_books["genre"]
    .dropna()
    .nunique()
    if not finished_books.empty
    else 0
)


# --------------------------------------------------
# KPI DISPLAY
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "📚 Books Read",
    books_read,
)

col2.metric(
    "⭐ Average Rating",
    avg_rating,
)

col3.metric(
    "📄 Pages Read",
    f"{total_pages:,}",
)

col4.metric(
    "🎨 Genres Read",
    genre_count,
)


# --------------------------------------------------
# LIBRARY
# --------------------------------------------------

st.divider()

st.subheader("📚 Library")

if not df.empty:

    display_df = (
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
        ]
        .rename(
            columns={
                "title": "Title",
                "author": "Author",
                "genre": "Genre",
                "pages": "Pages",
                "my_rating": "My Rating",
                "status": "Status",
                "read_finish_date": "Read Finish Date",
            }
        )
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

else:

    st.info(
        "No books added yet. "
        "Use the sidebar to add your first book!"
    )


# --------------------------------------------------
# FAVOURITE BOOK
# --------------------------------------------------

if not finished_books.empty:

    favourite = (
        finished_books
        .sort_values(
            "my_rating",
            ascending=False,
        )
        .iloc[0]
    )

    st.divider()

    st.subheader(
        "🌟 Current Favourite"
    )

    fav_col1, fav_col2 = st.columns(2)

    with fav_col1:

        st.write(
            f"**{favourite['title']}**"
        )

        st.write(
            f"Author: {favourite['author']}"
        )

        st.write(
            f"Genre: {favourite['genre']}"
        )

        st.write(
            f"Rating: ⭐ {favourite['my_rating']}/5"
        )

    with fav_col2:

        st.metric(
            "Pages",
            int(favourite["pages"] or 0),
        )
