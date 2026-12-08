-- Total books

SELECT COUNT(*)
FROM books;

-- Average rating

SELECT AVG(my_rating)
FROM books;

-- Favourite genres

SELECT genre, AVG(my_rating)
FROM books
GROUP BY genre;