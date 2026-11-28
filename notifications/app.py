from datetime import datetime, timezone
import os
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)

app.config["DATABASE"] = os.getenv(
    "DATABASE_PATH",
    os.path.join(os.path.dirname(__file__), "notifications.db"),
)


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
    """Initialise la table notifications dans SQLite."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            customer_name TEXT NOT NULL DEFAULT '',
            customer_email TEXT NOT NULL DEFAULT '',
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    return "Bienvenue dans NaturaBloom - Service Notifications!"


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "notifications"}), 200


@app.route("/notifications", methods=["GET"])
def get_notifications():
    conn = get_db()
    rows = conn.execute("SELECT * FROM notifications ORDER BY id").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows]), 200


@app.route("/notifications/<int:notification_id>", methods=["GET"])
def get_notification(notification_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM notifications WHERE id = ?", (notification_id,)).fetchone()
    conn.close()

    if row is None:
        return jsonify({"error": "Notification introuvable"}), 404

    return jsonify(dict(row)), 200


@app.route("/notifications", methods=["POST"])
def send_notification():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({"error": "Le message de notification est obligatoire"}), 400

    order_id = data.get("order_id")
    customer_name = (data.get("customer_name") or "").strip()
    customer_email = (data.get("customer_email") or "").strip()
    created_at = datetime.now(timezone.utc).isoformat()

    conn = get_db()
    cursor = conn.execute(
        """
        INSERT INTO notifications (order_id, customer_name, customer_email, message, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (order_id, customer_name, customer_email, message, created_at),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM notifications WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()

    notification = dict(row)
    print(
        f"[NOTIFICATION #{notification['id']}] "
        f"Pour: {notification['customer_email'] or 'Client'} | {notification['message']}",
        flush=True,
    )

    return jsonify(notification), 201


if __name__ == "__main__":
    init_db()
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)
