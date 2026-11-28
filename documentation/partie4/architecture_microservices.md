# Partie 4 — Architecture Microservices et Docker Compose

## 1. Présentation des trois microservices

Chaque microservice est autonome : il possède son propre `app.py`, son propre `Dockerfile`, son propre `requirements.txt` et sa propre base de données SQLite persistée dans un volume Docker dédié.

### 1.1 Microservice `catalogue` (Port hôte `5001` → Conteneur `5000`)
- **Rôle :** Gérer les produits naturels NaturaBloom et leur stock disponible.
- **Base de données :** SQLite (`/app/data/catalogue.db`, volume `catalogue_data`), table `products (id, name, price, stock)`.
- **Endpoints API REST :**
  - `GET /` : Message de bienvenue.
  - `GET /health` : État de santé du service (`{"status": "ok", "service": "catalogue"}`).
  - `GET /products` : Liste tous les produits.
  - `GET /products/<id>` : Détails d'un produit (`404` si inexistant).
  - `POST /products` : Ajoute un produit (`name`, `price`, `stock`).
  - `PUT /products/<id>` : Modifie un produit existant.
  - `PATCH /products/<id>/stock` : Décrémente le stock lors d'une commande (`400` si stock insuffisant).
  - `DELETE /products/<id>` : Supprime un produit.

### 1.2 Microservice `commandes` (Port hôte `5002` → Conteneur `5000`)
- **Rôle :** Orchestrer les commandes clients et communiquer avec `catalogue` et `notifications`.
- **Base de données :** SQLite (`/app/data/commandes.db`, volume `commandes_data`), table `orders (id, customer_name, customer_email, product_id, product_name, quantity, unit_price, total_price, status, created_at)`.
- **Variables d'environnement :**
  - `CATALOGUE_URL=http://catalogue:5000`
  - `NOTIFICATIONS_URL=http://notifications:5000`
- **Endpoints API REST :**
  - `GET /` : Message de bienvenue.
  - `GET /health` : État de santé du service.
  - `GET /orders` : Liste toutes les commandes.
  - `GET /orders/<id>` : Détails d'une commande.
  - `POST /orders` : Crée une commande en 4 étapes :
    1. Appelle `GET http://catalogue:5000/products/<product_id>` pour vérifier existence, prix et stock.
    2. Appelle `PATCH http://catalogue:5000/products/<product_id>/stock` pour réserver la quantité demandée.
    3. Enregistre la commande dans `commandes.db` avec statut `CONFIRMED`.
    4. Appelle `POST http://notifications:5000/notifications` pour notifier le client.
  - `DELETE /orders/<id>` : Supprime une commande.

### 1.3 Microservice `notifications` (Port hôte `5003` → Conteneur `5000`)
- **Rôle :** Recevoir, tracer dans les logs et enregistrer durablement les notifications envoyées aux clients.
- **Base de données :** SQLite (`/app/data/notifications.db`, volume `notifications_data`), table `notifications (id, order_id, customer_name, customer_email, message, created_at)`.
- **Endpoints API REST :**
  - `GET /` : Message de bienvenue.
  - `GET /health` : État de santé du service.
  - `GET /notifications` : Liste toutes les notifications enregistrées.
  - `GET /notifications/<id>` : Consulte une notification précise.
  - `POST /notifications` : Enregistre une nouvelle notification et l'affiche dans la sortie standard du conteneur.

---

## 2. Orchestration avec Docker Compose

Le fichier [`docker-compose.yml`](../../docker-compose.yml) configure :
- **3 services** construits depuis leurs Dockerfiles respectifs (`./catalogue`, `./commandes`, `./notifications`).
- **3 ports distincts** exposés sur la machine hôte : `5001`, `5002` et `5003`.
- **1 réseau Docker personnalisé** : `naturabloom-net` (`driver: bridge`), permettant la résolution DNS interne par nom de service (`catalogue`, `notifications`, `commandes`).
- **3 volumes persistants** : `catalogue_data`, `commandes_data`, `notifications_data` montés sur `/app/data`.
- **Healthchecks** sur `/health` toutes les 10 secondes et `depends_on` avec `condition: service_healthy` pour garantir que `commandes` démarre uniquement lorsque `catalogue` et `notifications` sont prêts.

---

## 3. Validation et tests exécutés

Les tests couvrent :
1. Les **tests unitaires** de chaque microservice (`catalogue`, `commandes`, `notifications`).
2. Les **tests de persistance SQLite** (les données restent disponibles après ré-ouverture de la connexion / redémarrage des conteneurs).
3. Les **tests de communication inter-services** (scénario nominal de commande et cas d'erreur : produit inexistant `404`, stock insuffisant `400`).
4. La **validation Docker Compose** (`docker compose config`, `docker compose up --build -d`, `docker compose ps`, appels HTTP sur `localhost:5001`, `5002` et `5003`, puis `docker compose restart` pour prouver la persistance des volumes).
