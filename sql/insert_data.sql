-- PUBLISHERS
INSERT INTO publishers (name) VALUES
    ('Penguin Random House'),
    ('HarperCollins'),
    ('Simon & Schuster'),
    ('Oxford University Press'),
    ('Macmillan Publishers');

-- AUTHORS
INSERT INTO authors (name) VALUES
    ('J.K. Rowling'),
    ('George Orwell'),
    ('Stephen King'),
    ('Toni Morrison'),
    ('Malcolm Gladwell');

-- CUSTOMERS
INSERT INTO customers (name, email, phone) VALUES
    ('Alice Johnson', 'alice@gmail.com', '555-1001'),
    ('Bob Smith', 'bob@gmail.com', '555-1002'),
    ('Carlos Rivera', 'carlos@gmail.com', '555-1003'),
    ('Diana Prince', 'diana@gmail.com', '555-1004'),
    ('Ethan Hunt', 'ethan@gmail.com', '555-1005');

-- BOOKS
INSERT INTO books (title, isbn, price, publisher_id) VALUES
    ('Harry Potter and the Sorcerer''s Stone', '978-0439708180', 15.99, 1),
    ('1984',                                   '978-0451524935', 12.99, 2),
    ('The Shining',                            '978-0307743657', 14.99, 3),
    ('Beloved',                                '978-1400033416', 13.99, 4),
    ('The Tipping Point',                      '978-0316346627', 11.99, 5),
    ('Animal Farm',                            '978-0451526342', 9.99,  2),
    ('It',                                     '978-1501156700', 18.99, 3);

-- BOOK_AUTHORS
INSERT INTO book_authors (book_id, author_id) VALUES
    (1, 1),
    (2, 2),
    (3, 3),
    (4, 4),
    (5, 5),
    (6, 2),
    (7, 3);

-- CUSTOMER_ORDERS
INSERT INTO customer_orders (customer_id, order_date, status) VALUES
    (1, '2024-01-10 10:00:00', 'shipped'),
    (2, '2024-01-15 11:30:00', 'paid'),
    (3, '2024-02-01 09:00:00', 'pending'),
    (4, '2024-02-14 14:00:00', 'cancelled'),
    (5, '2024-03-05 16:00:00', 'shipped'),
    (1, '2024-03-20 10:00:00', 'paid');

-- ORDER_ITEMS
INSERT INTO order_items (order_id, book_id, qty, unit_price) VALUES
    (1, 1, 2, 15.99),
    (1, 2, 1, 12.99),
    (2, 3, 1, 14.99),
    (3, 4, 3, 13.99),
    (4, 5, 1, 11.99),
    (5, 6, 2, 9.99),
    (5, 7, 1, 18.99),
    (6, 1, 1, 15.99);

-- PAYMENTS
INSERT INTO payments (order_id, amount, method, paid_at) VALUES
    (1, 44.97, 'card',             '2024-01-10 10:30:00'),
    (2, 14.99, 'cash_on_delivery', '2024-01-15 12:00:00'),
    (5, 38.97, 'card',             '2024-03-05 16:30:00'),
    (6, 15.99, 'card',             '2024-03-20 10:30:00');
