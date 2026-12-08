import streamlit as st

# Page title

st.title("📚 Book Database")

st.write("Add a book")

# Inputs

title = st.text_input("Book Title")

author = st.text_input("Author")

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

# Button

if st.button("Add Book"):

    st.success("Book added!")

    st.write("### Book Details")

    st.write(f"**Title:** {title}")

    st.write(f"**Author:** {author}")

    st.write(f"**Rating:** {rating}/5")

    st.write(f"**Status:** {status}")