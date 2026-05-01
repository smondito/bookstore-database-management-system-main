# Bookstore Database Management System

**Tech stack:** Flask (Python) + PostgreSQL + psycopg2 + HTML/CSS.

This project is a clean, local web app for a bookstore database. It supports the required CRUD-style actions and JOIN queries across a Phase 2 style schema.

## What you can do in the app

1) Dashboard page
Shows total counts for Books, Customers, Orders, and Payments.

2) Books page
Shows all books with Author and Publisher using JOIN queries, and includes a search box (title or author).

3) Customers page
Shows all customers and includes a form to add a new customer.

4) Orders page
Shows all orders with customer and payment info using JOIN queries.
You can add an order (pick customer, pick book, enter quantity), update order status, and delete orders only when status is cancelled.

5) Payments page
Shows payment rows with order and customer details.

## Project structure

```
bookstore_app/
  app.py
  db.py
  requirements.txt
  templates/
  static/
  sql/
```

## Prerequisites

1) Python 3.10 or newer (macOS: use `python3`)

2) PostgreSQL installed and running

3) A database that contains the bookstore tables created by `sql/schema.sql`

## Step 1: Create and load the database

If the schema and seed data are already loaded, this step can be skipped.

1) Open Terminal.

2) Connect to PostgreSQL using `psql`.

Example A (Unix socket path and custom port):

```bash
psql -h /tmp -p 9999 -U YOURNAME -d YOURNAME
```

Example B (localhost TCP):

```bash
psql -h localhost -p 5432 -U postgres -d postgres
```

3) Create the tables and load the sample data.

Run these commands from the Terminal inside the `bookstore_app/` folder:

```bash
psql -h /tmp -p 9999 -U YOURNAME -d YOURNAME -f "sql/schema.sql"
psql -h /tmp -p 9999 -U YOURNAME -d YOURNAME -f "sql/insert_data.sql"
```

If `localhost` is being used, replace `/tmp` and `9999` with the correct host and port.

4) Optional: open `psql` and verify tables and data:

```sql
\dt
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM books;
SELECT COUNT(*) FROM customer_orders;
SELECT COUNT(*) FROM payments;
```

Optional: load extra seed data bundled with this app:

```bash
psql -h /tmp -p 9999 -U YOURNAME -d YOURNAME -f "sql/more_seed_data.sql"
```

## Step 2: Configure database connection for the Flask app

The app reads these environment variables.

1) `DB_HOST`
2) `DB_PORT`
3) `DB_NAME`
4) `DB_USER`
5) `DB_PASSWORD` (optional, only needed if your server requires password authentication)

### Set environment variables in your Terminal (recommended)

```bash
export DB_HOST=/tmp
export DB_PORT=9999
export DB_NAME=YOURNAME
export DB_USER=YOURNAME
export DB_PASSWORD="PASSWORD_IF_NEEDED"
export FLASK_SECRET_KEY="change-me"
```

## Step 3: Install and run the Flask app

1) Open Terminal.

2) Go into the app folder:

```bash
cd /path/to/bookstore_app
```

3) Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

4) Install dependencies:

```bash
pip install -r requirements.txt
```

5) Start the app:

```bash
python3 app.py
```

6) Open the app in your browser:

```text
http://127.0.0.1:5000/
```

7) Optional: verify database connection:

```text
http://127.0.0.1:5000/health
```

## Database tables used (Phase 2 schema)

The app uses these tables.

1) `customers(customer_id, name, email, phone)`
2) `publishers(publisher_id, name)`
3) `authors(author_id, name)`
4) `books(book_id, title, isbn, price, publisher_id)`
5) `book_authors(book_id, author_id)`
6) `customer_orders(order_id, customer_id, order_date, status)`
7) `order_items(order_id, book_id, qty, unit_price)`
8) `payments(payment_id, order_id, amount, method, paid_at)`

## Important rules enforced by the app

1) Order statuses are limited to `pending`, `paid`, `shipped`, `cancelled` (matches the CHECK constraint in the schema).

2) Add order inserts into `customer_orders` with status `pending`, then inserts into `order_items` and uses `books.price` as `unit_price`.

3) Delete order is only allowed when the status is `cancelled`. The app deletes related rows from `order_items` first, then deletes from `customer_orders`.

## SQL used by the app

The SQL statements used by the app are listed in:

`sql/app_queries.sql`

## Troubleshooting

### “fe_sendauth: no password supplied”

The PostgreSQL server requires a password.

Fix option A: export `DB_PASSWORD` in your Terminal before starting the app.

Fix option B: use `~/.pgpass` so you do not have to export a password:

```bash
printf "/tmp:9999:*:YOURNAME:YOUR_PASSWORD\n" >> ~/.pgpass
chmod 600 ~/.pgpass
```

### “connection refused” / wrong socket or port

1) Confirm you can connect with `psql` using the exact same host, port, db, and user.

2) Make sure `DB_HOST` and `DB_PORT` you exported match that working `psql` command.

### “relation does not exist” (tables missing)

The schema has not been loaded into the target database. Run the schema and seed SQL commands against the correct database.

