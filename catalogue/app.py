import os
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)

app.config["DATABASE"] = os.getenv(
    "DATABASE_PATH",
    os.path.join(os.path.dirname(__file__), "catalogue.db"),
)

INITIAL_PRODUCTS = [
    ("Crème Hydratante Aloe Vera", 19.90, 15),
    ("Huile Essentielle Lavande", 12.50, 20),
    ("Savon Naturel Karité", 6.50, 30),
]


def get_db():
    """Ouvre une connexion SQLite avec accès aux colonnes par nom."""
    db_path = app.config["DATABASE"]
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(seed=True):
    """Initialise la table products et insère quelques produits par défaut si vide."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 10
        )
    """)

    # Compatibilité si la table existait déjà sans la colonne stock
    columns = [row["name"] for row in conn.execute("PRAGMA table_info(products)").fetchall()]
    if "stock" not in columns:
        conn.execute("ALTER TABLE products ADD COLUMN stock INTEGER NOT NULL DEFAULT 10")

    if seed:
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
                INITIAL_PRODUCTS,
            )

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return "Bienvenue dans NaturaBloom - Service Catalogue!"


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "catalogue"}), 200


@app.route("/products", methods=["GET"])
def get_products():
    conn = get_db()
    products = conn.execute("SELECT * FROM products ORDER BY id").fetchall()
    conn.close()
    return jsonify([dict(p) for p in products]), 200


@app.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()

    if product is None:
        return jsonify({"error": "Produit introuvable"}), 404

    return jsonify(dict(product)), 200


@app.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    price = data.get("price")
    stock = data.get("stock", 10)

    if not name:
        return jsonify({"error": "Le nom du produit est obligatoire"}), 400

    try:
        price = float(price)
        stock = int(stock)
    except (TypeError, ValueError):
        return jsonify({"error": "Le prix doit être un nombre et le stock un entier"}), 400

    if price <= 0 or stock < 0:
        return jsonify({"error": "Le prix doit être positif et le stock >= 0"}), 400

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
        (name, round(price, 2), stock),
    )
    conn.commit()
    product = conn.execute("SELECT * FROM products WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()

    return jsonify(dict(product)), 201


@app.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    data = request.get_json(silent=True) or {}

    conn = get_db()
    existing = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if existing is None:
        conn.close()
        return jsonify({"error": "Produit introuvable"}), 404

    name = data.get("name", existing["name"])
    if isinstance(name, str):
        name = name.strip()
    if not name:
        conn.close()
        return jsonify({"error": "Le nom du produit ne peut pas être vide"}), 400

    try:
        price = float(data.get("price", existing["price"]))
        stock = int(data.get("stock", existing["stock"]))
    except (TypeError, ValueError):
        conn.close()
        return jsonify({"error": "Le prix doit être un nombre et le stock un entier"}), 400

    if price <= 0 or stock < 0:
        conn.close()
        return jsonify({"error": "Le prix doit être positif et le stock >= 0"}), 400

    conn.execute(
        "UPDATE products SET name = ?, price = ?, stock = ? WHERE id = ?",
        (name, round(price, 2), stock, product_id),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()

    return jsonify(dict(updated)), 200


@app.route("/products/<int:product_id>/stock", methods=["PATCH"])
def reduce_stock(product_id):
    data = request.get_json(silent=True) or {}

    try:
        quantity = int(data.get("quantity"))
    except (TypeError, ValueError):
        return jsonify({"error": "La quantité doit être un entier positif"}), 400

    if quantity <= 0:
        return jsonify({"error": "La quantité doit être supérieure à 0"}), 400

    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if product is None:
        conn.close()
        return jsonify({"error": "Produit introuvable"}), 404

    if product["stock"] < quantity:
        conn.close()
        return jsonify({
            "error": "Stock insuffisant",
            "available_stock": product["stock"],
        }), 400

    new_stock = product["stock"] - quantity
    conn.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, product_id))
    conn.commit()
    updated = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()

    return jsonify(dict(updated)), 200


@app.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    conn = get_db()
    existing = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if existing is None:
        conn.close()
        return jsonify({"error": "Produit introuvable"}), 404

    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Produit supprimé", "id": product_id}), 200


if __name__ == "__main__":
    init_db()
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
