-- SQL QUERIES USED BY THE FLASK APP
-- Schema matches bookstore-db/schema.sql

-- Dashboard counts
SELECT COUNT(*)::int AS count FROM books;
SELECT COUNT(*)::int AS count FROM customers;
SELECT COUNT(*)::int AS count FROM customer_orders;
SELECT COUNT(*)::int AS count FROM payments;

-- Books list + search (title or author)
SELECT
  b.book_id,
  b.title,
  a.name AS author_name,
  p.name AS publisher_name,
  b.price
FROM books b
JOIN book_authors ba ON b.book_id = ba.book_id
JOIN authors a ON ba.author_id = a.author_id
JOIN publishers p ON b.publisher_id = p.publisher_id
WHERE ($1 = '')
   OR (LOWER(b.title) LIKE LOWER($2))
   OR (LOWER(a.name)  LIKE LOWER($3))
ORDER BY b.book_id;

-- Customers list
SELECT customer_id, name, email, phone
FROM customers
ORDER BY customer_id;

-- Add customer
INSERT INTO customers (name, email, phone)
VALUES ($1, $2, $3);

-- Orders list (join to customers + payments)
SELECT
  co.order_id,
  c.customer_id,
  c.name AS customer_name,
  co.order_date,
  co.status,
  pay.amount AS payment_amount,
  pay.method AS payment_method
FROM customer_orders co
JOIN customers c ON c.customer_id = co.customer_id
LEFT JOIN payments pay ON pay.order_id = co.order_id
ORDER BY co.order_date DESC, co.order_id DESC;

-- Add order (create order)
INSERT INTO customer_orders (customer_id, status)
VALUES ($1, 'pending')
RETURNING order_id;

-- Get current book price (to set unit_price)
SELECT price FROM books WHERE book_id = $1;

-- Add order item
INSERT INTO order_items (order_id, book_id, qty, unit_price)
VALUES ($1, $2, $3, $4);

-- Update order status
UPDATE customer_orders
SET status = $1
WHERE order_id = $2;

-- Delete cancelled order (FK-safe: delete items first)
SELECT status FROM customer_orders WHERE order_id = $1;
DELETE FROM order_items WHERE order_id = $1;
DELETE FROM customer_orders WHERE order_id = $1 AND status = 'cancelled';

-- Payments list (join to orders + customers)
SELECT
  pay.payment_id,
  pay.order_id,
  c.name AS customer_name,
  pay.amount,
  pay.method,
  pay.paid_at
FROM payments pay
JOIN customer_orders co ON co.order_id = pay.order_id
JOIN customers c ON c.customer_id = co.customer_id
ORDER BY pay.payment_id DESC;
