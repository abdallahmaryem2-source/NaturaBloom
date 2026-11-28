# Captures d'écran à réaliser et Guide de Vidéo de Soutenance

## 1. Liste complète des captures d'écran à réaliser

Placez vos captures d'écran dans le dossier `documentation/captures/` (ex. `capture_01_docker_desktop.png`, etc.) :

| N° | Partie | Élément à capturer | Commande / Écran conseillé |
|---|---|---|---|
| **C1** | Partie 2 | Docker Desktop en fonctionnement | Fenêtre Docker Desktop montrant *Engine running* |
| **C2** | Partie 2 | Versions Docker et Compose | PowerShell : `docker --version` et `docker compose version` |
| **C3** | Partie 2 | Test du conteneur officiel `hello-world` | PowerShell : `docker run --rm hello-world` |
| **C4** | Partie 2 | Dépôt GitHub NaturaBloom en ligne | Navigateur sur votre repo GitHub après `git push` |
| **C5** | Partie 3 | Structure du projet dans VS Code | Explorateur VS Code ouvert sur `NaturaBloom/` |
| **C6** | Partie 3 | Conteneur autonome `catalogue` | PowerShell : `docker build` + `docker run` + accès `http://localhost:5050/products` |
| **C7** | Partie 4 | Démarrage des 3 microservices | PowerShell : `docker compose up --build -d` |
| **C8** | Partie 4 | État des conteneurs actifs et sains | PowerShell : `docker compose ps` (statut `Up (healthy)`) |
| **C9** | Partie 4 | Liste des produits dans le navigateur | Navigateur sur `http://localhost:5001/products` |
| **C10** | Partie 4 | Création d'une commande (`POST /orders`) | PowerShell : `Invoke-RestMethod` sur `http://localhost:5002/orders` |
| **C11** | Partie 4 | Vérification de la baisse de stock | Navigateur ou PowerShell sur `http://localhost:5001/products/1` |
| **C12** | Partie 4 | Notification enregistrée et logs Docker | `http://localhost:5003/notifications` + `docker compose logs notifications` |
| **C13** | Partie 4 | Test de persistance après redémarrage | `docker compose restart` puis `http://localhost:5002/orders` et `5003/notifications` |
| **C14** | Validation | Résultat des tests automatisés Python | PowerShell : `python -m unittest discover -s tests -v` (`OK`) |

---

## 2. Guide pour la vidéo de démonstration (5 à 10 minutes)

**Objectif :** Présenter clairement le diagnostic Cloud, l'architecture microservices et une démonstration en direct fluide pour M. Kais LOUKIL.

### Plan chronologique recommandé (environ 7-8 minutes)

1. **Introduction & Contexte (0:00 – 1:00)**
   - Présentez-vous (Licence 3 E-business, cours de Cloud Computing).
   - Présentez la PME **NaturaBloom** et l'objectif du projet : passer d'une infrastructure monolithique fragile à une architecture microservices conteneurisée prête pour le Cloud.

2. **Partie 1 : Diagnostic et Stratégie Cloud (1:00 – 2:30)**
   - Montrez brièvement le rapport ou les tableaux de la Partie 1 (`Cloud Public` recommandé, association `PaaS`, `DBaaS`, `FaaS`, `SaaS`).
   - Expliquez pourquoi le Cloud Public et les microservices répondent aux besoins d'élasticité et de disponibilité d'une PME e-business.

3. **Partie 2 & 3 : Environnement Docker et Conteneurisation (2:30 – 3:30)**
   - Montrez Docker Desktop actif, `docker --version` et `docker run --rm hello-world`.
   - Montrez l'arborescence dans VS Code et la séparation en 3 dossiers (`catalogue/`, `commandes/`, `notifications/`) + `docker-compose.yml`.

4. **Partie 4 : Démonstration en direct des 3 microservices (3:30 – 6:30)**
   - Lancez `docker compose ps` pour montrer les 3 conteneurs `healthy` sur les ports `5001`, `5002`, `5003`.
   - Affichez `http://localhost:5001/products` dans le navigateur (3 produits initiaux, noter le stock initial du produit #1 = `15`).
   - Dans PowerShell, exécutez une commande client sur `http://localhost:5002/orders` (ex. quantité `2`).
   - Montrez immédiatement :
     - La réponse JSON `CONFIRMED` avec `notification_sent: true`.
     - Le stock du produit #1 passé à `13` sur `http://localhost:5001/products/1`.
     - La notification enregistrée sur `http://localhost:5003/notifications` et visible dans `docker compose logs notifications`.
   - Exécutez `docker compose restart` et actualisez `http://localhost:5002/orders` et `5003/notifications` pour prouver la persistance via les volumes SQLite.

5. **Tests automatisés, GitHub & Conclusion (6:30 – 7:30)**
   - Lancez `python -m unittest discover -s tests -v` pour montrer que tous les tests passent.
   - Montrez le dépôt GitHub avec le `README.md`.
   - Concluez sur les perspectives Cloud (déploiement PaaS + DBaaS PostgreSQL + FaaS pour les e-mails).
