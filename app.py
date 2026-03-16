
from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DATABASE = "shop.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if os.path.exists(DATABASE):
        return

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price INTEGER NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            password TEXT NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    products = [
        (1, "Клавиатура механическая", 15000),
        (2, "Робот-пылесос", 11000),
        (3, "Мобильный телефон", 20000),
        (4, "Тапочки домашние", 300)
    ]

    orders = [
        (1, "8800", 3, 1),
        (2, "5553", 4, 3),
        (3, "5350", 2, 2)
    ]

    cur.executemany("INSERT INTO products VALUES (?, ?, ?)", products)
    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", orders)

    conn.commit()
    conn.close()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/products")
def products():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, price FROM products")
    rows = cur.fetchall()
    conn.close()

    result = []
    for r in rows:
        result.append({
            "id": r["id"],
            "name": r["name"],
            "price": r["price"]
        })
    return jsonify(result)

@app.route("/order", methods=["POST"])
def order():
    data = request.get_json()
    order_id = data.get("order_id")
    password = data.get("password")

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT orders.id, orders.quantity, products.name, products.price
        FROM orders
        JOIN products ON orders.product_id = products.id
        WHERE orders.id=? AND orders.password=?
    """, (order_id, password))

    row = cur.fetchone()
    conn.close()

    if not row:
        return jsonify({"error": "Неверный номер заказа или пароль"}), 401

    return jsonify({
        "order_id": row["id"],
        "product_name": row["name"],
        "price": row["price"],
        "quantity": row["quantity"],
        "total_price": row["price"] * row["quantity"]
    })

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
