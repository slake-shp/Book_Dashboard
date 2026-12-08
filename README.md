# Book Dashboard

---

## Repository Structure

```text
book_dashboard/

├── data/
│   └── books.db
│
├── app/
│   ├── v1_basic_form.py
│   ├── v2_sql_connection.py
│   ├── v3_sidebar_layout.py
│   ├── v4_database_write.py
│   ├── v5_dashboard_metrics.py
│   ├── v6_data_visualisation.py
│   ├── v7_library_explorer.py
│   ├── v8_basic_dashboard.py
│   ├── v9_autolookup.py
│
├── scripts/
│   └── setup_database.py
│
├── sql/
│   ├── 01_create_book_schema.sql
│   ├── 02_insert_books.sql
│   └── 03_test_queries.sql
│
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Setup

Build a fresh database:

```bash
python scripts/setup_database.py
```

```text
Read schema
↓
Create database
↓
Create books table
↓
Done
```

The script will:

- Delete any existing database
- Create a fresh SQLite database
- Apply the schema
- Load sample books

---

## 1. Database Design

```text
SQLIte
Python
DB Browser for SQLite
```

Creating a database using SQLite so no server setup and a single file relational database for using in this project. 

```text
books.db
```

## Schema

```text

┌─────────────┐
│    books    │
├─────────────┤
│ book_id PK  │
│ title       │
│ author      │
│ genre       │
│ pages       │
│ my_rating   │
│ status      │
│ finish_date │
└─────────────┘

┌─────────────────────────────────────────┐
│ books                                   │
├─────────────────────────────────────────┤
│ book_id                                 │
│ INTEGER                                 │
│ PK, AUTOINCREMENT                       │
│ Unique book identifier                  │
├─────────────────────────────────────────┤
│ title                                   │
│ TEXT NOT NULL                           │
│ Book title                              │
├─────────────────────────────────────────┤
│ author                                  │
│ TEXT NOT NULL                           │
│ Author name                             │
├─────────────────────────────────────────┤
│ genre                                   │
│ TEXT                                    │
│ Book genre                              │
├─────────────────────────────────────────┤
│ pages                                   │
│ INTEGER CHECK(pages > 0)                │
│ Number of pages                         │
├─────────────────────────────────────────┤
│ my_rating                               │
│ INTEGER CHECK(1-5)                      │
│ Personal rating                         │
├─────────────────────────────────────────┤
│ status                                  │
│ TEXT                                    │
│ Wishlist/Reading/Finished/DNF           │
├─────────────────────────────────────────┤
│ read_finish_date                        │
│ DATE                                    │
│ Date reading completed                  │
└─────────────────────────────────────────┘
```

---

## v1_basic_form.py

Creates a simple Streamlit app for adding books into the book database with some user input needed. This version is only for inputting books into the database and doesn't show if there are any duplicates or allow for interaction with the data.

```text
User enters book
↓
Clicks button
↓
Data displayed on screen
```
## v2_sql_connection.py

Connection between Streamlit and SQLite in order to display data for books already added in database. 

## v3_sidebar_layout.py

Adding a sidebar for adding books to the database using the basic schema, mostly adding to the general layout and styling of how the dashboard will become.

## v4_database_write.py

Connecting the first 3 versions and lessons together to create the database.

## v5_dashboard_metrics.py

Adding metrics to dashboard - instead of just number of books and average rating it also includes pages and genres for a better understanding of the data. 
The steps from database to dashboard have started. 

## v6_data_visualisation.py

Taking the dashboard metrics and creating charts to go along with this to ensure there is a reason for the dashboard/database and to show insights into the data. 

## v7_library_explorer.py

Make more of an exploration of database - include sorting, filtering and searching features.

## v8_basic_dashboard.py

Addition of some CSS to create a style reminiscent of Good Reads for the dashboard overall. 

## v9_auto_lookup.py

Moving from a database with all details filled in by user to having requests where some metadata is retrieved and added into the database via HTTP. 

```text
Title
Author
↓
Open Library lookup
↓
Genre = API value
Pages = API value
↓
Save immediately
```
