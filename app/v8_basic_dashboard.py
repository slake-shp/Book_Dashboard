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
# CUSTOM CSS
# --------------------------------------------------

st.markdown(
    """
<style>

/* Import */
@import url('https://fonts.googleapis.com/css2?family=Merriweather:wght@300;400;700&display=swap');

/* Main app */
html, body, [class*="css"] {
    font-family: 'Merriweather', serif;
}

/* Background */
.stApp {
    background-color: #F8F5F0;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #ECE4D8;
}

/* Main title */
.main-title {
    font-size: 3rem;
    color: #563D2D;
    font-weight: 700;
    margin-bottom: 0;
}

.subtitle {
    color: #6E5743;
    font-size: 1rem;
    margin-top: 0;
}

/* KPI cards */
.metric-card {
    background: white;
    border-radius: 15px;
    padding: 20px;
    border-left: 6px solid #8B5E3C;
    box-shadow: 0px 3px 10px rgba(0,0,0,0.08);
}

.metric-title {
    font-size: 14px;
    color: #7A6B5D;
}

.metric-value {
    font-size: 34px;
    font-weight: bold;
    color: #563D2D;
}

/* Section headings */
.section-title {
    color: #563D2D;
    font-weight: bold;
    font-size: 1.5rem;
    margin-top: 20px;
}

/* Success messages */
.stSuccess {
    border-radius: 10px;
}

/* Buttons */
.stButton button {
    width: 100%;
    background-color: #7B5738;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px;
    font-weight: bold;
}

.stButton button:hover {
    background-color: #5B3C24;
    color: white;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    background-color: white;
    border-radius: 15px;
    padding: 10px;
}

</style>
""",
    unsafe_allow_html=True,
)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    """
<div class="main-title">
📚 My Reading Dashboard
</div>

<div class="subtitle">
A personal library inspired by Goodreads
</div>
""",
    unsafe_allow_html=True,
)

st.divider()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header("📖 Add Book")

    with st.form(
        "book_form",
        clear_on_submit=True
    ):

        title = st.text_input("Title")

        author = st.text_input("Author")

        genre = st.text_input("Genre")

        pages = st.number_input(
            "Pages",
            min_value=1,
            value=300,
        )

        rating = st.slider(
            "My Rating",
            min_value=1,
            max_value=5,
            value=3,
        )

        status = st.selectbox(
            "Status",
            [
                "Wishlist",
                "Reading",
                "Finished",
                "DNF",
            ],
        )

        finish_date = st.date_input(
            "Finish Date",
        )

        add_book = st.form_submit_button(
            "➕ Add Book"
        )

# --------------------------------------------------
# INSERT BOOK
# --------------------------------------------------

if add_book:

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
            f"✅ Added '{title}'"
        )

        st.rerun()

    except sqlite3.IntegrityError:

        st.error(
            "This book already exists."
        )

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

books_read = len(
    df[df["status"] == "Finished"]
)

avg_rating = (
    round(
        df[
            df["status"] == "Finished"
        ]["my_rating"].mean(),
        1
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

genres = (
    df["genre"].nunique()
    if not df.empty
    else 0
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(
        f"""
<div class="metric-card">
<div class="metric-title">
Books Read
</div>
<div class="metric-value">
{books_read}
</div>
</div>
""",
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f"""
<div class="metric-card">
<div class="metric-title">
Average Rating
</div>
<div class="metric-value">
⭐ {avg_rating}
</div>
</div>
""",
        unsafe_allow_html=True,
    )

with col3:
    st.markdown(
        f"""
<div class="metric-card">
<div class="metric-title">
Pages Read
</div>
<div class="metric-value">
{total_pages:,}
</div>
</div>
""",
        unsafe_allow_html=True,
    )

with col4:
    st.markdown(
        f"""
<div class="metric-card">
<div class="metric-title">
Genres Read
</div>
<div class="metric-value">
{genres}
</div>
</div>
""",
        unsafe_allow_html=True,
    )

# --------------------------------------------------
# LIBRARY
# --------------------------------------------------

st.markdown(
    """
<div class="section-title">
📚 My Library
</div>
""",
    unsafe_allow_html=True,
)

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
        "No books added yet."
    )

# --------------------------------------------------
# FAVOURITE BOOK
# --------------------------------------------------

if not df.empty:

    favourite = df.sort_values(
        "my_rating",
        ascending=False
    ).iloc[0]

    st.markdown(
        f"""
### 🌟 Current Favourite

**{favourite['title']}**

Author: {favourite['author']}

Genre: {favourite['genre']}

Rating: ⭐ {favourite['my_rating']}/5
"""
    )