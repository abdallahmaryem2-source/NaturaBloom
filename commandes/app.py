from datetime import datetime, timezone
import os
import sqlite3
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

app.config["DATABASE"] = os.getenv(
    "DATABASE_PATH",
    os.path.join(os.path.dirname(__file__), "commandes.db"),
)
app.config["CATALOGUE_URL"] = os.getenv("CATALOGUE_URL", "http://catalogue:5000")
app.config["NOTIFICATIONS_URL"] = os.getenv("NOTIFICATIONS_URL", "http://notifications:5000")


def get_db():
    """Ouvre une connexion SQLite avec accès aux colonnes par nom."""
    db_path = app.config["DATABASE"]
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialise la table orders dans SQLite."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total_price REAL NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return "Bienvenue dans NaturaBloom - Service Commandes!"


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "commandes"}), 200


@app.route("/orders", methods=["GET"])
def get_orders():
    conn = get_db()
    orders = conn.execute("SELECT * FROM orders ORDER BY id").fetchall()
    conn.close()
    return jsonify([dict(o) for o in orders]), 200


@app.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    conn = get_db()
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    conn.close()

    if order is None:
        return jsonify({"error": "Commande introuvable"}), 404

    return jsonify(dict(order)), 200


@app.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True) or {}
    customer_name = (data.get("customer_name") or "").strip()
    customer_email = (data.get("customer_email") or "").strip()
    product_id = data.get("product_id")
    quantity = data.get("quantity", 1)

    if not customer_name or not customer_email:
        return jsonify({"error": "Le nom et l'email du client sont obligatoires"}), 400

    try:
        product_id = int(product_id)
        quantity = int(quantity)
    except (TypeError, ValueError):
        return jsonify({"error": "product_id et quantity doivent être des entiers"}), 400

    if quantity <= 0:
        return jsonify({"error": "La quantité doit être supérieure à 0"}), 400

    catalogue_url = app.config["CATALOGUE_URL"].rstrip("/")
    notifications_url = app.config["NOTIFICATIONS_URL"].rstrip("/")

    # 1. Vérifier que le produit existe dans le microservice Catalogue
    try:
        product_resp = requests.get(f"{catalogue_url}/products/{product_id}", timeout=5)
    except requests.RequestException:
        return jsonify({"error": "Service Catalogue indisponible"}), 503

    if product_resp.status_code == 404:
        return jsonify({"error": "Produit introuvable dans le catalogue"}), 404
    if product_resp.status_code != 200:
        return jsonify({"error": "Erreur lors de la consultation du catalogue"}), 502

    product = product_resp.json()
    if product.get("stock", 0) < quantity:
        return jsonify({
            "error": "Stock insuffisant",
            "available_stock": product.get("stock", 0),
        }), 400

    # 2. Mettre à jour le stock dans le microservice Catalogue
    try:
        stock_resp = requests.patch(
            f"{catalogue_url}/products/{product_id}/stock",
            json={"quantity": quantity},
            timeout=5,
        )
    except requests.RequestException:
        return jsonify({"error": "Service Catalogue indisponible lors de la mise à jour du stock"}), 503

    if stock_resp.status_code == 400:
        return jsonify(stock_resp.json()), 400
    if stock_resp.status_code != 200:
        return jsonify({"error": "Impossible de réserver le stock"}), 502

    # 3. Enregistrer la commande dans SQLite
    unit_price = float(product["price"])
    total_price = round(unit_price * quantity, 2)
    created_at = datetime.now(timezone.utc).isoformat()

    conn = get_db()
    cursor = conn.execute(
        """
        INSERT INTO orders (
            customer_name, customer_email, product_id, product_name,
            quantity, unit_price, total_price, status, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            customer_name,
            customer_email,
            product_id,
            product["name"],
            quantity,
            unit_price,
            total_price,
            "CONFIRMED",
            created_at,
        ),
    )
    conn.commit()
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()

    order_data = dict(order)

    # 4. Envoyer une notification au microservice Notifications
    notification_sent = False
    try:
        notif_resp = requests.post(
            f"{notifications_url}/notifications",
            json={
                "order_id": order_data["id"],
                "customer_name": customer_name,
                "customer_email": customer_email,
                "message": (
                    f"Commande #{order_data['id']} confirmée pour {quantity} x "
                    f"{product['name']} (Total : {total_price:.2f} €)."
                ),
            },
            timeout=5,
        )
        notification_sent = notif_resp.status_code in (200, 201)
    except requests.RequestException:
        notification_sent = False

    order_data["notification_sent"] = notification_sent
    return jsonify(order_data), 201


@app.route("/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    conn = get_db()
    existing = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if existing is None:
        conn.close()
        return jsonify({"error": "Commande introuvable"}), 404

    conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Commande supprimée", "id": order_id}), 200


if __name__ == "__main__":
    init_db()
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
