-- INSERT: a new order for an existing customer
INSERT INTO customer_orders (customer_id, order_date, status)
VALUES (3, CURRENT_TIMESTAMP, 'pending');

-- UPDATE: update order status to shipped
UPDATE customer_orders
SET status = 'shipped'
WHERE order_id = 3;

-- DELETE: delete a cancelled order
DELETE FROM order_items
WHERE order_id = 4;

DELETE FROM customer_orders
WHERE order_id = 4 AND status = 'cancelled';

-- SELECT 1: get all books with their author and publisher
SELECT b.title, a.name AS author, p.name AS publisher, b.price
FROM books b
JOIN book_authors ba ON b.book_id = ba.book_id
JOIN authors a ON ba.author_id = a.author_id
JOIN publishers p ON b.publisher_id = p.publisher_id;

-- SELECT 2: get all orders for a customer with payment status
SELECT c.name, co.order_id, co.order_date, co.status,
       pay.amount, pay.method
FROM customers c
JOIN customer_orders co ON c.customer_id = co.customer_id
LEFT JOIN payments pay ON co.order_id = pay.order_id
ORDER BY co.order_date;
