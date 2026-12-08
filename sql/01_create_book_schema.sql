CREATE TABLE books (

    book_id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT NOT NULL,

    author TEXT NOT NULL,

    genre TEXT,

    pages INTEGER CHECK(pages > 0),

    my_rating INTEGER CHECK(my_rating BETWEEN 1 AND 5),

    status TEXT CHECK (
        status IN (
            'Wishlist',
            'Reading',
            'Finished',
            'DNF'
        )
    ),

    read_finish_date DATE,

    UNIQUE(title, author)

);