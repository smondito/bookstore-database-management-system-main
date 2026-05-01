import os
from decimal import Decimal

from flask import Flask, flash, redirect, render_template, request, url_for

from db import execute, fetch_all, fetch_one


app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key-change-me")

ALLOWED_ORDER_STATUSES = ("pending", "shipped", "cancelled", "paid")


@app.get("/")
def index():
    stats = {
        "books": fetch_one("SELECT COUNT(*)::int AS count FROM books")["count"],
        "customers": fetch_one("SELECT COUNT(*)::int AS count FROM customers")["count"],
        "orders": fetch_one("SELECT COUNT(*)::int AS count FROM customer_orders")["count"],
        "payments": fetch_one("SELECT COUNT(*)::int AS count FROM payments")["count"],
    }
    return render_template("index.html", stats=stats)


@app.get("/books")
def books():
    q = (request.args.get("q") or "").strip()

    sql = """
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
        WHERE (%s = '')
           OR (LOWER(b.title) LIKE LOWER(%s))
           OR (LOWER(a.name)  LIKE LOWER(%s))
        ORDER BY b.book_id;
    """
    like = f"%{q}%"
    rows = fetch_all(sql, (q, like, like))
    return render_template("books.html", books=rows, q=q)


@app.get("/customers")
def customers():
    rows = fetch_all(
        """
        SELECT customer_id, name, email, phone
        FROM customers
        ORDER BY customer_id;
        """
    )
    return render_template("customers.html", customers=rows)


@app.post("/customers/add")
def add_customer():
    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip()
    phone = (request.form.get("phone") or "").strip() or None

    if not name or not email:
        flash("Name and email are required.", "error")
        return redirect(url_for("customers"))

    try:
        execute(
            "INSERT INTO customers (name, email, phone) VALUES (%s, %s, %s);",
            (name, email, phone),
        )
        flash("Customer added.", "success")
    except Exception as e:
        flash(f"Could not add customer: {e}", "error")

    return redirect(url_for("customers"))


@app.get("/orders")
def orders():
    orders_rows = fetch_all(
        """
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
        """
    )

    customers_rows = fetch_all(
        "SELECT customer_id, name FROM customers ORDER BY name, customer_id;"
    )
    books_rows = fetch_all(
        "SELECT book_id, title, price FROM books ORDER BY title, book_id;"
    )
    return render_template(
        "orders.html",
        orders=orders_rows,
        customers=customers_rows,
        books=books_rows,
        allowed_statuses=ALLOWED_ORDER_STATUSES,
    )


@app.post("/orders/add")
def add_order():
    customer_id = request.form.get("customer_id")
    book_id = request.form.get("book_id")
    qty_raw = request.form.get("qty")

    try:
        customer_id = int(customer_id)
        book_id = int(book_id)
        qty = int(qty_raw)
        if qty <= 0:
            raise ValueError("Quantity must be > 0")
    except Exception:
        flash("Invalid customer, book, or quantity.", "error")
        return redirect(url_for("orders"))

    try:
        price_row = fetch_one("SELECT price FROM books WHERE book_id = %s;", (book_id,))
        if not price_row:
            flash("Book not found.", "error")
            return redirect(url_for("orders"))

        unit_price = price_row["price"]
        if isinstance(unit_price, Decimal):
            unit_price = unit_price.quantize(Decimal("0.01"))

        order_row = execute(
            """
            INSERT INTO customer_orders (customer_id, status)
            VALUES (%s, 'pending')
            RETURNING order_id;
            """,
            (customer_id,),
            returning=True,
        )
        order_id = order_row["order_id"]

        execute(
            """
            INSERT INTO order_items (order_id, book_id, qty, unit_price)
            VALUES (%s, %s, %s, %s);
            """,
            (order_id, book_id, qty, unit_price),
        )

        flash(f"Order #{order_id} created (pending).", "success")
    except Exception as e:
        flash(f"Could not create order: {e}", "error")

    return redirect(url_for("orders"))


@app.post("/orders/<int:order_id>/status")
def update_order_status(order_id: int):
    new_status = (request.form.get("status") or "").strip()
    if new_status not in ALLOWED_ORDER_STATUSES:
        flash("Invalid order status.", "error")
        return redirect(url_for("orders"))

    try:
        execute(
            "UPDATE customer_orders SET status = %s WHERE order_id = %s;",
            (new_status, order_id),
        )
        flash(f"Order #{order_id} updated to '{new_status}'.", "success")
    except Exception as e:
        flash(f"Could not update order status: {e}", "error")

    return redirect(url_for("orders"))


@app.post("/orders/<int:order_id>/delete")
def delete_order(order_id: int):
    try:
        row = fetch_one(
            "SELECT status FROM customer_orders WHERE order_id = %s;", (order_id,)
        )
        if not row:
            flash("Order not found.", "error")
            return redirect(url_for("orders"))

        if row["status"] != "cancelled":
            flash("Only cancelled orders can be deleted.", "error")
            return redirect(url_for("orders"))

        execute("DELETE FROM order_items WHERE order_id = %s;", (order_id,))
        execute(
            "DELETE FROM customer_orders WHERE order_id = %s AND status = 'cancelled';",
            (order_id,),
        )
        flash(f"Order #{order_id} deleted.", "success")
    except Exception as e:
        flash(f"Could not delete order: {e}", "error")

    return redirect(url_for("orders"))


@app.get("/payments")
def payments():
    rows = fetch_all(
        """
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
        """
    )
    return render_template("payments.html", payments=rows)


@app.get("/health")
def health():
    try:
        fetch_one("SELECT 1 AS ok;")
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}, 500


if __name__ == "__main__":
    app.run(debug=True)

