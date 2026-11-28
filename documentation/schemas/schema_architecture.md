# Schémas d'architecture — NaturaBloom

## 1. Architecture globale Docker & Microservices

![Schéma d'architecture microservices NaturaBloom](./architecture_microservices.png)

```mermaid
flowchart LR
    Client["Client / Navigateur / PowerShell"] -->|HTTP :5001| Cat["Service Catalogue\nFlask + SQLite"]
    Client -->|HTTP :5002| Cmd["Service Commandes\nFlask + SQLite"]
    Client -->|HTTP :5003| Notif["Service Notifications\nFlask + SQLite"]

    subgraph DockerNet["Réseau Docker : naturabloom-net (bridge)"]
        Cmd -->|"1. GET /products/id\n2. PATCH /products/id/stock"| Cat
        Cmd -->|"3. POST /notifications"| Notif
    end

    Cat --- VolCat[("Volume\ncatalogue_data")]
    Cmd --- VolCmd[("Volume\ncommandes_data")]
    Notif --- VolNotif[("Volume\nnotifications_data")]
```

---

## 2. Diagramme de séquence d'une commande client

```mermaid
sequenceDiagram
    actor C as Client
    participant Cmd as Microservice Commandes (:5002)
    participant Cat as Microservice Catalogue (:5001)
    participant Notif as Microservice Notifications (:5003)

    C->>Cmd: POST /orders (client, product_id, quantity)
    Cmd->>Cat: GET /products/{id}
    Cat-->>Cmd: 200 OK (prix, stock disponible)
    Cmd->>Cat: PATCH /products/{id}/stock (quantity)
    Cat-->>Cmd: 200 OK (stock mis à jour)
    Note over Cmd: Enregistrement dans commandes.db (CONFIRMED)
    Cmd->>Notif: POST /notifications (order_id, email, message)
    Note over Notif: Enregistrement dans notifications.db + log stdout
    Notif-->>Cmd: 201 Created
    Cmd-->>C: 201 Created (détails commande + notification_sent: true)
```
