# Partie 3 — Application Conteneurisée

## 1. Analyse et correction du travail initial

Avant l'extension vers l'architecture microservices complète, le dossier `catalogue/` contenait une première ébauche d'application conteneurisée :

- [`catalogue/app.py`](../../catalogue/app.py) : application Flask exposant `/` et `GET /products` avec une base SQLite `catalogue.db`.
- [`catalogue/Dockerfile`](../../catalogue/Dockerfile) : image basée sur `python:3.12-slim`, copie des dépendances et de `app.py`, exposition du port `5000`.
- [`catalogue/requirements.txt`](../../catalogue/requirements.txt) : contenait une erreur de saisie bloquante (`flsak` au lieu de `flask`).

### Corrections apportées sans supprimer le travail existant
1. Correction de `flsak` → `flask` dans [`catalogue/requirements.txt`](../../catalogue/requirements.txt).
2. Conservation des routes existantes (`/` retournant `"Bienvenue dans NaturaBloom - Service Catalogue!"` et `GET /products`) et de la table `products` (`id`, `name`, `price`), complétées par la gestion du `stock`, la prise en charge de `DATABASE_PATH` et des produits initiaux insérés automatiquement si la base est vide.

---

## 2. Vérification d'un conteneur autonome (Single Container)

Une construction et une exécution isolée du conteneur **Catalogue** ont été réellement effectuées :

```powershell
cd C:\Users\graja\Desktop\NaturaBloom\NaturaBloom
docker build -t naturabloom-catalogue-standalone ./catalogue
docker run -d --rm --name naturabloom-cat-single -p 5050:5000 naturabloom-catalogue-standalone
```

### Résultats vérifiés via `localhost`
- `GET http://localhost:5050/` → `Bienvenue dans NaturaBloom - Service Catalogue!`
- `GET http://localhost:5050/products` → liste JSON des 3 produits initiaux (`Crème Hydratante Aloe Vera`, `Huile Essentielle Lavande`, `Savon Naturel Karité`).
- Arrêt propre du conteneur de test via `docker stop naturabloom-cat-single`.
