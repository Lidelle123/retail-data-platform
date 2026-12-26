# Retail Data Platform - RetailMarket

Projet pédagogique de plateforme de données commerciales, réalisé dans le cadre des TP2 à TP6.

**Auteur : Dzikang Vanella**

## Présentation

Le projet simule une enseigne de distribution et met en place une chaîne de traitement allant de la génération des données à leur restitution dans un tableau de bord. Il combine un Data Warehouse PostgreSQL, des transformations dbt, un Data Lake Spark et des API REST Flask.

Les données sont synthétiques : 500 produits, 5 000 clients, 20 magasins et 20 000 commandes, répartis sur cinq régions françaises.

## Installation

Prérequis : Git, Python avec pip et venv, Docker et Docker Compose. Les commandes ci-dessous sont prévues pour Linux ou un shell Bash. Une connexion Internet est nécessaire pour installer les dépendances, récupérer les images Docker et charger Chart.js.

Cloner le dépôt depuis GitHub (remplacer `<URL_DU_DEPOT>` par son URL), puis créer l'environnement Python :

```bash
git clone <URL_DU_DEPOT>
cd retail-data-platform
python3 -m venv .venvDW
source .venvDW/bin/activate
python -m pip install -r requirements.txt
```

Les versions indiquées correspondent à l'environnement de réalisation ; le fichier requirements.txt ne fixe pas les versions, donc une installation ultérieure peut résoudre des versions différentes. En cas d'incompatibilité dbt, vérifier `dbt --version` et utiliser un environnement compatible avec les versions indiquées.

## Initialisation du Data Warehouse

Toutes les commandes suivantes sont lancées depuis la racine du dépôt, sauf indication contraire.

### 1. Démarrer PostgreSQL

```bash
docker compose up -d postgres
docker compose ps
```

Attendre que PostgreSQL soit `healthy`. Lors de la première initialisation du volume, `init/01-init.sql` crée la base `retail_dw`, en complément de `retail_oltp`.

Configuration locale pédagogique : hôte `localhost`, port `5432`, utilisateur `admin`, mot de passe `admin123`. Ces identifiants sont destinés uniquement à cette démonstration locale, et non à un environnement de production.

### 2. Créer les schémas et tables

```bash
docker compose exec -T postgres psql -U admin -d retail_dw -v ON_ERROR_STOP=1 < sql/01-schema.sql
```

### 3. Générer et ingérer les données

```bash
python generate.py
python ingest.py
python test_doublon.py
```

Le générateur crée les fichiers produits, clients et magasins dans `data/` et les tables de commandes dans `retail_oltp`. L'ingestion contrôle les clés, doublons, quantités, prix et références avant de charger le schéma `staging`. Le test de doublon vérifie le rejet d'une copie contenant un doublon.

### 4. Charger le schéma en étoile et créer les vues analytiques

```bash
docker compose exec -T postgres psql -U admin -d retail_dw -v ON_ERROR_STOP=1 < sql/02-chargement.sql
docker compose exec -T postgres psql -U admin -d retail_dw -v ON_ERROR_STOP=1 < sql/04-serving.sql
docker compose exec -T postgres psql -U admin -d retail_dw -v ON_ERROR_STOP=1 < sql/05-controles.sql
```

Les contrôles vérifient notamment les volumes source/cible, la cohérence des marges et du chiffre d'affaires. Les scripts de création et de chargement SQL sont destinés à une base neuve : ne pas les rejouer aveuglément sur une base déjà initialisée.

## TP2 - Transformations dbt

Créer le fichier `~/.dbt/profiles.yml` (si un fichier existe déjà, ajouter le profil sans supprimer les autres) :

```yaml
retail_dbt:
  outputs:
    dev:
      dbname: retail_dw
      host: localhost
      pass: admin123
      port: 5432
      schema: dbt_retail
      threads: 2
      type: postgres
      user: admin
  target: dev
```

```bash
cd retail_dbt
dbt debug
dbt run
dbt test
cd ..
```

Le projet comprend cinq modèles : `stg_clients`, `stg_produits`, `ventes_enrichies`, `ventes_par_categorie` et `ventes_par_produit`. Les tests dbt vérifient la qualité des données, notamment les quantités valides.

## TP3 - Data Lake Spark

Ce TP met en œuvre une architecture Medallion composée de trois couches :

- **Bronze** : acquisition des données brutes depuis les fichiers CSV, JSON et PostgreSQL.
- **Silver** : nettoyage des données, suppression des doublons, contrôle des valeurs et conversion au format Parquet.
- **Gold** : agrégation des ventes par catégorie, produit et magasin, avec calcul du chiffre d'affaires, de la marge et des quantités vendues.

### Exécution du pipeline

La couche Bronze est alimentée avec Python sur la machine hôte. Les traitements Silver et Gold sont exécutés avec PySpark dans le conteneur Docker.

Depuis la racine du projet, après la génération des données, exécuter :

```bash
python spark/01_bronze.py
docker compose up -d spark
docker compose exec -T spark /opt/spark/bin/spark-submit spark/02_silver.py
docker compose exec -T spark /opt/spark/bin/spark-submit spark/03_gold.py
```

### Vérification et comparaison des couches Bronze et Silver

Vérification du contenu et du schéma des données Silver, comparaison du nombre de lignes et des tailles des fichiers :

```bash
docker compose exec -T spark /opt/spark/bin/spark-submit spark/verifier_silver.py
docker compose exec -T spark /opt/spark/bin/spark-submit spark/04_comparaison_volumes.py
python spark/05_comparaison_tailles.py
```

### Comparaison des résultats dbt et Gold

Cette étape nécessite l'exécution préalable des modèles dbt du TP2 et de la couche Gold du TP3.

```bash
python spark/08_export_dbt.py
docker compose exec -T spark /opt/spark/bin/spark-submit spark/09_comparaison_dbt_gold.py
```

Le dernier script vérifie la cohérence des résultats entre les deux architectures en comparant, pour chaque catégorie de produits :

- Le chiffre d'affaires ;
- Les quantités vendues ;
- La marge totale.

Le résultat attendu est :

```text
VALIDATION OK : dbt et Gold correspondent.
```

> **Remarque :** les données du Data Lake sont générées automatiquement lors de l'exécution du pipeline. En cas d'erreur d'écriture, vérifier les permissions du dossier `datalake/` pour l'utilisateur du conteneur Spark.

## TP4 - API REST CRUD

```bash
python backend/app.py
```

L'API est accessible sur `http://localhost:5000`. Les produits et magasins sont gérés en mémoire ; les modifications ne persistent pas après redémarrage.

| Méthode | Route                                  | Fonction     |
| ------- | -------------------------------------- | ------------ |
| GET     | `/api/produits` ou `/api/magasins`     | Liste        |
| GET     | `/api/produits/1` ou `/api/magasins/1` | Détail       |
| POST    | `/api/produits` ou `/api/magasins`     | Création     |
| PUT     | `/api/produits/1` ou `/api/magasins/1` | Modification |
| DELETE  | `/api/produits/1` ou `/api/magasins/1` | Suppression  |

Exemples dans un second terminal :

```bash
curl http://localhost:5000/api/magasins
curl -i -X POST http://localhost:5000/api/magasins -H 'Content-Type: application/json' -d '{"nom":"Retail Nantes","ville":"Nantes"}'
curl -i -X POST http://localhost:5000/api/produits -H 'Content-Type: application/json' -d '{"nom":"Produit invalide","prix":-10}'
```

La création valide renvoie HTTP 201 ; le prix négatif est refusé avec HTTP 400.

## TP5 - API analytique PostgreSQL

Arrêter l'API du TP4 avec `Ctrl+C` avant de lancer celle du TP5 : elles utilisent toutes les deux le port 5000.

```bash
python backend/retail_api.py
```

| Route GET                    | Description                                           |
| ---------------------------- | ----------------------------------------------------- |
| `/api/health`                | Vérification de la connexion PostgreSQL               |
| `/api/kpi`                   | Indicateurs globaux                                   |
| `/api/ventes/regions`        | Ventes par région, filtre `region` facultatif         |
| `/api/ventes/categories`     | Ventes par catégorie, filtre `categorie` facultatif   |
| `/api/produits/top?limit=10` | Top produits par quantité (limite de 1 à 10)          |
| `/api/magasins/performance`  | Performance des magasins, filtres `ville` et `region` |

```bash
curl http://localhost:5000/api/health
curl http://localhost:5000/api/kpi
curl 'http://localhost:5000/api/produits/top?limit=5'
curl 'http://localhost:5000/api/magasins/performance?ville=Paris'
```

## TP6 - Dashboard analytique

Avec l'API du TP5 en cours d'exécution, ouvrir [http://localhost:5000/dashboard](http://localhost:5000/dashboard).

Le tableau de bord présente quatre KPI (chiffre d'affaires, marge, commandes et panier moyen), quatre graphiques (catégories, régions, top produits et magasins), un tableau détaillé des magasins, un filtre régional et un bouton d'actualisation avec l'heure du dernier chargement.

Le filtre régional agit sur les ventes régionales et les magasins ; les KPI, catégories et top produits restent globaux. Le bouton Actualiser recharge les données via l'API sans recharger la page.

Pour vérifier les KPI directement dans PostgreSQL :

```bash
docker compose exec -T postgres psql -U admin -d retail_dw -c 'SELECT * FROM serving.kpi_global;'
```

Comparer les résultats SQL avec `/api/kpi` et les valeurs affichées dans le dashboard. Pour tester l'actualisation, attendre quelques secondes, cliquer sur Actualiser et vérifier le changement d'heure.

## Architecture

```mermaid
flowchart TD
    A[Generation Python / Faker] --> B[PostgreSQL OLTP]
    A --> C[Fichiers CSV et JSON]
    B --> D[Ingestion et controles]
    C --> D
    D --> E[Staging PostgreSQL]
    E --> F[Warehouse en etoile]
    E --> G[Modeles dbt]
    F --> H[Vues serving]
    H --> I[API Flask]
    I --> J[Dashboard Chart.js]
    B --> K[Bronze]
    C --> K
    K --> L[Silver Parquet]
    L --> M[Gold Parquet]
    G --> N[Comparaison dbt / Gold]
    M --> N
```

## Organisation du dépôt

```text
retail-data-platform/
├── backend/
│   ├── app.py                 # API CRUD en mémoire (TP4)
│   ├── retail_api.py          # API analytique (TP5)
│   └── templates/dashboard.html # Dashboard (TP6)
├── init/01-init.sql           # Création de retail_dw
├── retail_dbt/                # Modèles et tests dbt (TP2)
├── schemas/                   # Schémas étoile et flocon
├── spark/                     # Pipeline et comparaisons (TP3)
├── sql/                       # Schémas, chargement, analyses et contrôles
├── docker-compose.yml
├── generate.py
├── ingest.py
├── test_doublon.py
├── requirements.txt
└── README.md
```

## Technologies et environnement de réalisation

| Technologie    | Version utilisée                                  |
| -------------- | ------------------------------------------------- |
| Python         | 3.14.4                                            |
| PostgreSQL     | 17                                                |
| Docker         | 29.1.3                                            |
| Docker Compose | 2.40.3                                            |
| dbt Core       | 1.13.0-b1                                         |
| dbt-postgres   | 1.11.0                                            |
| Apache Spark   | 3.5.8 (image Docker)                              |
| Bibliothèques  | Pandas, Faker, SQLAlchemy, psycopg2-binary, Flask |
| Frontend       | HTML, CSS, JavaScript, Chart.js                   |
