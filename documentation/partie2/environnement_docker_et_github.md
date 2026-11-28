# Partie 2 — Environnement Docker et GitHub

## 1. Vérification de l'environnement Docker

Les vérifications suivantes ont été réellement exécutées sur le poste de travail Windows avec **Docker Desktop** actif :

### 1.1 Versions installées
- **Docker Engine / CLI :** `Docker version 29.9.3, build 5457199`
- **Docker Compose :** `Docker Compose version v5.7.1`

Commandes exécutées :
```powershell
docker --version
docker compose version
```

### 1.2 Test de bon fonctionnement du moteur Docker (`hello-world`)
Commande exécutée :
```powershell
docker run --rm hello-world
```
Résultat observé :
- Le démon Docker a téléchargé l'image officielle `hello-world`, créé et exécuté le conteneur avec succès, puis affiché :
  `Hello from Docker! This message shows that your installation appears to be working correctly.`

---

## 2. Configuration de Git et préparation du dépôt GitHub

### 2.1 Vérifications effectuées en local
- **Git installé :** `git version 2.56.1.windows.1`
- **Configuration locale détectée :**
  - `user.name` : `abdallahmaryem2-source`
  - `user.email` : `abdallahmaryem2@gmail.com`
- **Fichiers de structure préparés :**
  - [`.gitignore`](../../.gitignore) adapté pour Python, bases SQLite locales (`*.db`), caches (`__pycache__/`) et dossiers IDE.
  - [`README.md`](../../README.md) complet avec architecture, installation, lancement et tests.

### 2.2 Commandes exactes pour initialiser et envoyer le projet sur GitHub

> **Action à effectuer par l'étudiante :** créer d'abord un dépôt vide nommé `NaturaBloom` sur votre compte GitHub (`https://github.com/new`), sans ajouter de README ni `.gitignore` depuis l'interface web (puisqu'ils existent déjà localement).

Ensuite, exécutez dans PowerShell :
```powershell
cd C:\Users\graja\Desktop\NaturaBloom\NaturaBloom
git init -b main
git add .
git commit -m "Projet NaturaBloom : microservices Flask, SQLite, Docker Compose et documentation"
git remote add origin https://github.com/<votre-identifiant>/NaturaBloom.git
git push -u origin main
```

---

## 3. Captures d'écran nécessaires pour la Partie 2

1. **Docker Desktop ouvert** montrant le statut `Engine running` (vert).
2. **Terminal PowerShell** affichant les sorties de `docker --version`, `docker compose version` et `docker run --rm hello-world`.
3. **Page du dépôt GitHub** après le `git push`, montrant l'arborescence complète (`catalogue/`, `commandes/`, `notifications/`, `documentation/`, `docker-compose.yml`, `README.md`).
