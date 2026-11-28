import importlib.util
import os
import tempfile
import threading
import unittest
from pathlib import Path

import requests
from werkzeug.serving import make_server

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_service_module(service_name):
    """Charge dynamiquement le module app.py d'un microservice."""
    module_path = PROJECT_ROOT / service_name / "app.py"
    spec = importlib.util.spec_from_file_location(f"{service_name}_app", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


catalogue_mod = load_service_module("catalogue")
commandes_mod = load_service_module("commandes")
notifications_mod = load_service_module("notifications")


class ServerThread(threading.Thread):
    """Lance une application Flask dans un thread local sur un port libre."""

    def __init__(self, app):
        super().__init__(daemon=True)
        self.server = make_server("127.0.0.1", 0, app)
        self.port = self.server.server_port
        self.url = f"http://127.0.0.1:{self.port}"

    def run(self):
        self.server.serve_forever()

    def shutdown(self):
        self.server.shutdown()
        self.server.server_close()


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        catalogue_mod.app.config["DATABASE"] = os.path.join(self.temp_dir.name, "catalogue.db")
        catalogue_mod.init_db(seed=True)
        self.client = catalogue_mod.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_home_and_health(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("NaturaBloom - Service Catalogue", resp.get_data(as_text=True))

        health = self.client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["status"], "ok")

    def test_initial_products_and_crud(self):
        resp = self.client.get("/products")
        self.assertEqual(resp.status_code, 200)
        products = resp.get_json()
        self.assertEqual(len(products), 3)

        # Création d'un produit
        create_resp = self.client.post(
            "/products",
            json={"name": "Baume Lèvres Miel", "price": 8.5, "stock": 12},
        )
        self.assertEqual(create_resp.status_code, 201)
        created = create_resp.get_json()
        self.assertEqual(created["name"], "Baume Lèvres Miel")
        self.assertEqual(created["stock"], 12)

        # Lecture du produit créé
        get_resp = self.client.get(f"/products/{created['id']}")
        self.assertEqual(get_resp.status_code, 200)
        self.assertEqual(get_resp.get_json()["price"], 8.5)

        # Mise à jour du produit
        put_resp = self.client.put(
            f"/products/{created['id']}",
            json={"price": 9.0, "stock": 20},
        )
        self.assertEqual(put_resp.status_code, 200)
        self.assertEqual(put_resp.get_json()["price"], 9.0)
        self.assertEqual(put_resp.get_json()["stock"], 20)

        # Suppression du produit
        del_resp = self.client.delete(f"/products/{created['id']}")
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(self.client.get(f"/products/{created['id']}").status_code, 404)

    def test_reduce_stock_validation(self):
        resp = self.client.patch("/products/1/stock", json={"quantity": 5})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.get_json()["stock"], 10)

        # Stock insuffisant
        bad_resp = self.client.patch("/products/1/stock", json={"quantity": 999})
        self.assertEqual(bad_resp.status_code, 400)


class NotificationsTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        notifications_mod.app.config["DATABASE"] = os.path.join(self.temp_dir.name, "notifications.db")
        notifications_mod.init_db()
        self.client = notifications_mod.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_send_and_list_notifications(self):
        resp = self.client.post(
            "/notifications",
            json={
                "order_id": 1,
                "customer_name": "Lina",
                "customer_email": "lina@example.com",
                "message": "Commande confirmée",
            },
        )
        self.assertEqual(resp.status_code, 201)
        data = resp.get_json()
        self.assertEqual(data["order_id"], 1)

        list_resp = self.client.get("/notifications")
        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(len(list_resp.get_json()), 1)

        single_resp = self.client.get(f"/notifications/{data['id']}")
        self.assertEqual(single_resp.status_code, 200)
        self.assertEqual(single_resp.get_json()["customer_email"], "lina@example.com")

    def test_empty_message_rejected(self):
        resp = self.client.post("/notifications", json={"customer_email": "lina@example.com"})
        self.assertEqual(resp.status_code, 400)


class PersistenceTests(unittest.TestCase):
    """Vérifie la persistance SQLite après ré-initialisation de chaque service."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.cat_db = os.path.join(self.temp_dir.name, "catalogue.db")
        self.cmd_db = os.path.join(self.temp_dir.name, "commandes.db")
        self.notif_db = os.path.join(self.temp_dir.name, "notifications.db")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_sqlite_persistence_across_restarts(self):
        # Catalogue
        catalogue_mod.app.config["DATABASE"] = self.cat_db
        catalogue_mod.init_db(seed=True)
        cat_client = catalogue_mod.app.test_client()
        cat_client.post("/products", json={"name": "Huile d'Argan", "price": 24.0, "stock": 8})

        # Ré-initialisation comme lors d'un redémarrage conteneur
        catalogue_mod.init_db(seed=True)
        products = cat_client.get("/products").get_json()
        self.assertEqual(len(products), 4)
        self.assertTrue(any(p["name"] == "Huile d'Argan" for p in products))

        # Notifications
        notifications_mod.app.config["DATABASE"] = self.notif_db
        notifications_mod.init_db()
        notif_client = notifications_mod.app.test_client()
        notif_client.post("/notifications", json={"order_id": 42, "message": "Test persistance"})

        notifications_mod.init_db()
        notifs = notif_client.get("/notifications").get_json()
        self.assertEqual(len(notifs), 1)
        self.assertEqual(notifs[0]["order_id"], 42)


class MicroservicesCommunicationTests(unittest.TestCase):
    """Vérifie la communication HTTP réelle entre Catalogue, Commandes et Notifications."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        catalogue_mod.app.config["DATABASE"] = os.path.join(self.temp_dir.name, "catalogue.db")
        commandes_mod.app.config["DATABASE"] = os.path.join(self.temp_dir.name, "commandes.db")
        notifications_mod.app.config["DATABASE"] = os.path.join(self.temp_dir.name, "notifications.db")

        catalogue_mod.init_db(seed=True)
        commandes_mod.init_db()
        notifications_mod.init_db()

        self.catalogue_server = ServerThread(catalogue_mod.app)
        self.notifications_server = ServerThread(notifications_mod.app)
        self.catalogue_server.start()
        self.notifications_server.start()

        commandes_mod.app.config["CATALOGUE_URL"] = self.catalogue_server.url
        commandes_mod.app.config["NOTIFICATIONS_URL"] = self.notifications_server.url
        self.commandes_server = ServerThread(commandes_mod.app)
        self.commandes_server.start()

    def tearDown(self):
        self.commandes_server.shutdown()
        self.notifications_server.shutdown()
        self.catalogue_server.shutdown()
        self.temp_dir.cleanup()

    def test_end_to_end_order_flow(self):
        # 1. Créer une commande sur le service Commandes
        order_resp = requests.post(
            f"{self.commandes_server.url}/orders",
            json={
                "customer_name": "Sara",
                "customer_email": "sara@example.com",
                "product_id": 1,
                "quantity": 3,
            },
            timeout=5,
        )
        self.assertEqual(order_resp.status_code, 201)
        order = order_resp.json()
        self.assertEqual(order["product_name"], "Crème Hydratante Aloe Vera")
        self.assertEqual(order["quantity"], 3)
        self.assertAlmostEqual(order["total_price"], 59.70)
        self.assertEqual(order["status"], "CONFIRMED")
        self.assertTrue(order["notification_sent"])

        # 2. Vérifier que le stock du produit a bien diminué dans Catalogue (15 -> 12)
        product_resp = requests.get(f"{self.catalogue_server.url}/products/1", timeout=5)
        self.assertEqual(product_resp.status_code, 200)
        self.assertEqual(product_resp.json()["stock"], 12)

        # 3. Vérifier que le service Notifications a bien enregistré la notification
        notif_resp = requests.get(f"{self.notifications_server.url}/notifications", timeout=5)
        self.assertEqual(notif_resp.status_code, 200)
        notifications = notif_resp.json()
        self.assertEqual(len(notifications), 1)
        self.assertEqual(notifications[0]["order_id"], order["id"])
        self.assertEqual(notifications[0]["customer_email"], "sara@example.com")

        # 4. Vérifier que la commande est bien listée dans Commandes
        orders_resp = requests.get(f"{self.commandes_server.url}/orders", timeout=5)
        self.assertEqual(orders_resp.status_code, 200)
        self.assertEqual(len(orders_resp.json()), 1)

    def test_order_rejected_if_product_not_found_or_insufficient_stock(self):
        not_found_resp = requests.post(
            f"{self.commandes_server.url}/orders",
            json={
                "customer_name": "Sara",
                "customer_email": "sara@example.com",
                "product_id": 999,
                "quantity": 1,
            },
            timeout=5,
        )
        self.assertEqual(not_found_resp.status_code, 404)

        insufficient_resp = requests.post(
            f"{self.commandes_server.url}/orders",
            json={
                "customer_name": "Sara",
                "customer_email": "sara@example.com",
                "product_id": 1,
                "quantity": 500,
            },
            timeout=5,
        )
        self.assertEqual(insufficient_resp.status_code, 400)

        # Aucune commande ni notification créée
        self.assertEqual(len(requests.get(f"{self.commandes_server.url}/orders", timeout=5).json()), 0)
        self.assertEqual(len(requests.get(f"{self.notifications_server.url}/notifications", timeout=5).json()), 0)


if __name__ == "__main__":
    unittest.main()
