import os
from flask import Flask, render_template, request, redirect, url_for, jsonify
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import pooling

load_dotenv()  # lee .env

APP_NAME = os.getenv("APP_NAME", "Flask Inventory (MySQL)")
PORT = int(os.getenv("PORT", "5000"))

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_SSL = (os.getenv("DB_SSL", "true").lower() in ("1", "true", "yes"))

conn_kwargs = dict(
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    connection_timeout=5,
)

# SSL en MySQL Connector: usa ssl_disabled=False para requerir SSL.
# (Para validar CA en producción, pasa también ssl_ca=...)
if DB_SSL:
    conn_kwargs["ssl_disabled"] = False
else:
    conn_kwargs["ssl_disabled"] = True

app = Flask(__name__)

pool = pooling.MySQLConnectionPool(pool_name="inv_pool", pool_size=10, **conn_kwargs)

def init_db():
    conn = pool.get_connection()
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS items (
              id INT AUTO_INCREMENT PRIMARY KEY,
              name VARCHAR(255) NOT NULL,
              quantity INT NOT NULL DEFAULT 0,
              created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
              updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
                ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        cur.close()
    finally:
        conn.close()

@app.route("/health")
def health():
    return jsonify({"status": "ok", "app": APP_NAME})

@app.route("/")
def index():
    conn = pool.get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, name, quantity FROM items ORDER BY id")
        items = cur.fetchall()
        cur.close()
    finally:
        conn.close()
    return render_template("index.html", items=items)

@app.route("/add", methods=["GET", "POST"])
def add_item():
    if request.method == "POST":
        name = request.form["name"]
        quantity = int(request.form["quantity"])
        conn = pool.get_connection()
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO items (name, quantity) VALUES (%s, %s)", (name, quantity))
            conn.commit()
            cur.close()
        finally:
            conn.close()
        return redirect(url_for("index"))
    return render_template("add_item.html")

@app.route("/edit/<int:item_id>", methods=["GET", "POST"])
def edit_item(item_id):
    conn = pool.get_connection()
    try:
        if request.method == "POST":
            name = request.form["name"]
            quantity = int(request.form["quantity"])
            cur = conn.cursor()
            cur.execute("UPDATE items SET name=%s, quantity=%s WHERE id=%s", (name, quantity, item_id))
            conn.commit()
            cur.close()
            return redirect(url_for("index"))
        else:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT id, name, quantity FROM items WHERE id=%s", (item_id,))
            item = cur.fetchone()
            cur.close()
            if not item:
                return "Item not found", 404
            return render_template("edit_item.html", item=item)
    finally:
        conn.close()

@app.route("/delete/<int:item_id>")
def delete_item(item_id):
    conn = pool.get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM items WHERE id=%s", (item_id,))
        conn.commit()
        cur.close()
    finally:
        conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=PORT, debug=True)
