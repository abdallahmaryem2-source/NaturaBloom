# Partie 1 — Diagnostic et Stratégie Cloud pour NaturaBloom

**Projet :** Cloudifier une PME E-business avec une architecture microservices  
**Entreprise étudiée :** NaturaBloom (PME E-commerce de produits cosmétiques et naturels)  
**Filière :** Licence 3 E-business — **Matière :** Cloud Computing — **Enseignant :** M. Kais LOUKIL

---

## 1. Analyse de l'infrastructure actuelle de la PME

NaturaBloom est une PME e-business en croissance qui commercialise des soins naturels (crèmes hydratantes, huiles essentielles, savons artisanaux). Avant sa migration vers le Cloud, son système d'information repose généralement sur une **architecture traditionnelle monolithique et centralisée** :

- **Hébergement unique :** un serveur physique local ou un serveur mutualisé classique hébergeant à la fois la boutique web, la logique métier (catalogue, commandes, notifications) et une seule base de données.
- **Couplage fort :** toutes les fonctionnalités sont regroupées dans une seule application. Une panne ou une mise à jour sur la gestion des notifications ou des commandes bloque l'ensemble du site.
- **Exploitation manuelle :** sauvegardes ponctuelles manuelles, mises à jour effectuées directement sur le serveur, absence de conteneurisation et d'environnement de test reproductible.
- **Capacité fixe :** les ressources matérielles (CPU, RAM, disque) sont dimensionnées pour un trafic moyen et ne s'adaptent pas automatiquement aux campagnes promotionnelles ou pics saisonniers.

---

## 2. Identification des problèmes et des limites

| Catégorie | Problème identifié | Impact sur NaturaBloom | Limite technique / stratégique |
|---|---|---|---|
| **Disponibilité** | Point de défaillance unique (SPOF) | Arrêt complet des ventes en cas de panne serveur | Aucune redondance ni tolérance aux pannes |
| **Scalabilité** | Ressources fixes non élastiques | Ralentissements ou plantages lors des soldes / campagnes | Impossible d'augmenter uniquement le service le plus sollicité |
| **Maintenabilité** | Application monolithique couplée | Risque de régression à chaque modification | Déploiements lents, difficiles à tester indépendamment |
| **Sécurité & Données** | Sauvegardes manuelles et base unique | Risque de perte de commandes ou de données clients | Absence d'isolation des données par domaine métier |
| **Coûts** | Investissement fixe et maintenance locale | Coût élevé pour des ressources sous-utilisées hors pics | Modèle CAPEX rigide au lieu d'un paiement à l'usage (OPEX) |
| **Agilité** | Dépendance à l'environnement local | Erreurs « ça marche sur mon PC mais pas en production » | Manque de portabilité (avant l'adoption de Docker) |

---

## 3. Besoins fonctionnels et non fonctionnels

### 3.1 Besoins fonctionnels

| Domaine | Besoins fonctionnels |
|---|---|
| **Gestion du Catalogue** | Consulter la liste des produits, rechercher un produit par ID, ajouter, modifier ou supprimer un produit, suivre et mettre à jour le stock disponible. |
| **Gestion des Commandes** | Permettre à un client de passer une commande, vérifier l'existence du produit et la disponibilité du stock, calculer le montant total, enregistrer et consulter l'historique des commandes. |
| **Gestion des Notifications** | Envoyer automatiquement une confirmation au client après validation d'une commande, conserver un historique traçable des notifications envoyées et pouvoir les consulter. |
| **Administration** | Pouvoir tester, superviser et mettre à jour chaque module indépendamment via des API REST claires. |

### 3.2 Besoins non fonctionnels

| Critère | Exigence attendue |
|---|---|
| **Disponibilité** | Haute disponibilité (objectif >= 99,5 %), avec isolation des pannes entre services et redémarrage automatique (`restart`, `healthcheck`). |
| **Scalabilité** | Capacité à dupliquer indépendamment les services les plus chargés (ex. `catalogue` très consulté en lecture). |
| **Persistance** | Conservation durable des produits et des commandes (volumes persistants) même après redémarrage des conteneurs. |
| **Portabilité** | Exécution identique sur le poste de développement (Windows/Docker Desktop), en soutenance et sur un serveur Cloud. |
| **Maintenabilité** | Code modulaire, simple, documenté, testé automatiquement et versionné sur Git/GitHub. |
| **Maîtrise des coûts** | Architecture légère adaptée au budget d'une PME e-business, évolutive selon la croissance. |

---

## 4. Comparaison : Cloud Public, Cloud Privé et Cloud Hybride

| Critère | Cloud Public | Cloud Privé | Cloud Hybride |
|---|---|---|---|
| **Principe** | Ressources mutualisées fournies par un prestataire tiers (AWS, Azure, GCP, OVHcloud) via Internet. | Infrastructure dédiée exclusivement à l'entreprise (sur site ou hébergée). | Combinaison d'un Cloud privé (données sensibles) et d'un Cloud public (pics de charge / services web). |
| **Coût initial (CAPEX)** | Très faible (paiement à l'usage / OPEX). | Élevé (achat ou location dédiée, administration). | Moyen à élevé (gestion des deux environnements). |
| **Élasticité / Scalabilité** | Quasi illimitée et immédiate. | Limitée à la capacité matérielle achetée. | Forte (débordement possible vers le Cloud public). |
| **Sécurité & Contrôle** | Sécurité gérée en modèle partagé, certifications élevées mais infrastructure mutualisée. | Contrôle total physique et logique sur les données. | Données critiques isolées en privé, services exposés en public. |
| **Complexité de gestion** | Faible à modérée (services managés). | Élevée (équipe IT dédiée requise). | Élevée (orchestration, réseau et sécurité multi-sites). |
| **Délai de mise en œuvre** | Très rapide (quelques minutes à quelques heures). | Long (semaines ou mois). | Moyen à long. |
| **Adéquation PME E-business** | **Excellente** pour démarrer et grandir sans investissement lourd. | Trop coûteux pour une petite structure sans équipe sysadmin. | Pertinent seulement pour des PME soumises à de fortes contraintes réglementaires. |

---

## 5. Recommandation du modèle Cloud pour NaturaBloom

**Modèle recommandé : le Cloud Public.**

**Justification stratégique :**
1. **Budget maîtrisé pour une PME :** NaturaBloom évite d'investir dans des serveurs physiques coûteux et ne paie que les ressources réellement consommées.
2. **Élasticité e-commerce :** Lors d'opérations commerciales (Black Friday, fêtes, campagnes sur les réseaux sociaux), la boutique peut absorber les pics de trafic sans coupure.
3. **Rapidité de mise sur le marché (Time-to-Market) :** L'équipe peut déployer rapidement des conteneurs Docker et utiliser des services managés sans recruter d'administrateurs système dédiés.
4. **Fiabilité et sécurité :** Les grands fournisseurs de Cloud Public offrent des sauvegardes automatisées, du chiffrement et des SLA élevés bien supérieurs à un serveur local de PME.

---

## 6. Comparaison et association des modèles SaaS, PaaS, IaaS, FaaS, DBaaS et BMaaS

### 6.1 Tableau comparatif des modèles de services Cloud

| Modèle | Signification | Ce que gère le fournisseur | Ce que gère NaturaBloom | Avantages principaux | Inconvénients / limites |
|---|---|---|---|---|---|
| **SaaS** | Software as a Service | Tout (infra, runtime, application, données applicatives) | Paramétrage et utilisation métier | Déploiement immédiat, aucun développement requis | Personnalisation limitée |
| **PaaS** | Platform as a Service | Matériel, OS, runtime, mise à l'échelle plateforme | Code applicatif et données | Productivité élevée, déploiement simple de conteneurs/API | Dépendance possible au fournisseur |
| **IaaS** | Infrastructure as a Service | Serveurs physiques, réseau, stockage, virtualisation | OS, runtime, sécurité système, applications | Contrôle complet du système | Maintenance OS et sécurité à assurer |
| **FaaS** | Function as a Service (Serverless) | Serveurs, exécution, scaling automatique à la requête | Fonctions unitaires événementielles | Facturation à la milliseconde d'exécution, zéro serveur à gérer | Temps de démarrage à froid, adapté aux traitements courts |
| **DBaaS** | Database as a Service | Installation SGBD, sauvegardes, réplication, patchs | Schéma, requêtes et données métier | Haute disponibilité et sauvegardes automatiques des données | Coût supérieur à une base auto-hébergée |
| **BMaaS** | Bare Metal as a Service | Matériel physique dédié, réseau datacenter | OS complet, hyperviseur ou conteneurs, applications | Performances brutes sans surcouche de virtualisation | Coût élevé, élasticité lente (non adapté à une petite PME) |

### 6.2 Association concrète aux besoins de NaturaBloom

| Besoin spécifique de NaturaBloom | Modèle recommandé | Exemple d'usage concret dans NaturaBloom |
|---|---|---|
| **Microservices Flask (`catalogue`, `commandes`)** | **PaaS** (ou CaaS / conteneurs managés) | Héberger les conteneurs Docker Python/Flask (ex. Azure App Service, Render, Railway, Cloud Run) sans gérer l'OS. |
| **Stockage des produits, stocks et commandes** | **DBaaS** | Utiliser PostgreSQL/MySQL managé en production (dans le prototype universitaire : SQLite avec volumes Docker dédiés par service). |
| **Envoi asynchrone d'e-mails / notifications** | **FaaS** | Déclencher une fonction Serverless (AWS Lambda / Azure Functions) à chaque nouvelle commande pour envoyer l'e-mail client. |
| **Messagerie, CRM, comptabilité, support client** | **SaaS** | Utiliser des outils prêts à l'emploi (Brevo/SendGrid pour les e-mails, HubSpot/Zoho pour le CRM, Google Workspace). |
| **Environnement personnalisé ou passerelle réseau spécifique** | **IaaS** | VM Linux dédiée si besoin de configuration réseau sur mesure (optionnel pour une petite PME). |
| **Charges lourdes temps réel / calcul intensif dédié** | **BMaaS** | **Non retenu** pour NaturaBloom : surdimensionné et trop coûteux pour une PME e-business classique. |

---

## 7. Justification des choix techniques et stratégiques

1. **Architecture Microservices :** Découper l'application en trois services (`Catalogue`, `Commandes`, `Notifications`) permet d'isoler chaque responsabilité métier, de faciliter le travail en équipe, d'éviter qu'une panne sur les notifications ne bloque la création d'une commande et de faire évoluer chaque service indépendamment.
2. **Conteneurisation avec Docker et Docker Compose :** Garantit un environnement identique entre le PC de développement, le poste de soutenance et un déploiement Cloud (PaaS/CaaS).
3. **Python / Flask :** Framework léger, lisible et idéal pour concevoir rapidement des API REST propres à un niveau Licence 3 E-business.
4. **SQLite par microservice avec volumes Docker :** Respecte le principe *Database per Service* (aucune base partagée entre `catalogue`, `commandes` et `notifications`), tout en restant léger et sans configuration complexe pour le prototype universitaire. En production Cloud, chaque base SQLite peut être remplacée par une instance **DBaaS** dédiée.
5. **Communication via API REST HTTP/JSON :** Standard universel, interopérable et facile à tester avec PowerShell, `curl`, Postman ou des tests automatisés Python.
