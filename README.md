# NaturaBloom — Cloudifier une PME E-business avec une architecture microservices

**Filière :** 3ème année E-business — **Matière :** Cloud Computing — **Enseignant :** M. Kais LOUKIL

**NaturaBloom** est une application universitaire basée sur une architecture microservices avec **Python**, **Flask**, **SQLite** et **Docker**.

---

## Architecture des microservices

Le projet est composé de trois services autonomes qui communiquent en HTTP sur le réseau Docker `naturabloom-net` :

| Service | Rôle | Base de données & Volume | Port hôte | Port conteneur |
|---|---|---|---|---|
| **catalogue** | Gère les produits naturels et leur stock | SQLite (`catalogue_data`) | `5001` | `5000` |
| **commandes** | Enregistre les commandes clients, vérifie/décrémente le stock et déclenche la notification | SQLite (`commandes_data`) | `5002` | `5000` |
| **notifications** | Reçoit, trace et enregistre durablement les notifications clients | SQLite (`notifications_data`) | `5003` | `5000` |

### Flux d'une commande

1. Le client envoie `POST http://localhost:5002/orders` au service **Commandes**.
2. **Commandes** appelle **Catalogue** (`GET http://catalogue:5000/products/<id>`) pour vérifier l'existence, le prix et le stock du produit.
3. **Commandes** demande à **Catalogue** de décrémenter le stock (`PATCH http://catalogue:5000/products/<id>/stock`).
4. **Commandes** enregistre la commande dans sa base SQLite (`/app/data/commandes.db`).
5. **Commandes** envoie une notification à **Notifications** (`POST http://notifications:5000/notifications`), qui l'enregistre dans `/app/data/notifications.db`.

---

## Structure du projet

```text
NaturaBloom/
├── catalogue/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── commandes/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── notifications/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── tests/
│   └── test_microservices.py
├── documentation/
│   ├── partie1/diagnostic_et_strategie_cloud.md
│   ├── partie2/environnement_docker_et_github.md
│   ├── partie3/application_conteneurisee.md
│   ├── partie4/architecture_microservices.md
│   ├── schemas/
│   │   ├── schema_architecture.md
│   │   └── architecture_microservices.png
│   ├── captures/captures_et_guide_video.md
│   └── rapport_final/
│       └── Rapport_NaturaBloom.pdf
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

## Prérequis

- **Docker Desktop** installé et démarré.
- **Git** pour le versionnement vers GitHub.
- **Python 3.12+** (uniquement pour exécuter les tests unitaires en local hors Docker).

---

## Lancement avec Docker Desktop

1. Ouvrez un terminal PowerShell dans le dossier racine du projet :
   ```powershell
   cd C:\Users\graja\Desktop\NaturaBloom\NaturaBloom
   ```

2. Vérifiez la validité du fichier Compose :
   ```powershell
   docker compose config
   ```

3. Construisez les images et démarrez les trois microservices (avec `healthcheck` et volumes persistants) :
   ```powershell
   docker compose up --build -d
   ```

4. Vérifiez l'état des conteneurs :
   ```powershell
   docker compose ps
   ```

5. Consultez les logs (notamment pour observer les notifications en direct) :
   ```powershell
   docker compose logs -f
   ```

6. Redémarrez les services pour tester la persistance des volumes :
   ```powershell
   docker compose restart
   ```

7. Arrêtez les services (conserve les volumes SQLite) ou supprimez aussi les volumes (`-v`) :
   ```powershell
   docker compose down
   ```

---

## Tester les API manuellement (PowerShell)

### 1. Consulter les produits du Catalogue (port 5001)
```powershell
Invoke-RestMethod http://localhost:5001/products
```

### 2. Ajouter un nouveau produit
```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:5001/products `
  -ContentType "application/json" `
  -Body '{"name": "Lotion Tonique Rose", "price": 14.50, "stock": 10}'
```

### 3. Passer une commande (port 5002)
```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:5002/orders `
  -ContentType "application/json" `
  -Body '{"customer_name": "Emma", "customer_email": "emma@example.com", "product_id": 1, "quantity": 2}'
```

### 4. Vérifier les commandes, les notifications (port 5003) et le stock mis à jour
```powershell
Invoke-RestMethod http://localhost:5002/orders
Invoke-RestMethod http://localhost:5003/notifications
Invoke-RestMethod http://localhost:5001/products/1
```

---

## Exécution des tests automatisés

```powershell
pip install -r catalogue/requirements.txt -r commandes/requirements.txt -r notifications/requirements.txt
python -m unittest discover -s tests -v
```

---

## Envoi du projet sur GitHub

Créez d'abord un dépôt vide `NaturaBloom` sur GitHub, puis exécutez :

```powershell
cd C:\Users\graja\Desktop\NaturaBloom\NaturaBloom
git init -b main
git add .
git commit -m "Projet NaturaBloom complet : microservices, Docker Compose et documentation"
git remote add origin https://github.com/<votre-identifiant>/NaturaBloom.git
git push -u origin main
```
