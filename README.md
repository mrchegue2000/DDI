# DDI Prediction

Application web locale de recherche sur les interactions entre médicaments
(Drug-Drug Interactions, DDI). Elle associe une interface React, une API
FastAPI, des données issues d'OGBL-DDI, des fonctions d'exploration de graphe,
des requêtes SPARQL et des outils d'analyse GNN.

> **Avertissement médical :** ce projet est destiné à la recherche et à la
> démonstration. Il ne constitue pas un outil de diagnostic, de prescription
> ou de recommandation thérapeutique. Ne prenez aucune décision de soin à
> partir de ses résultats.

## Démarrage rapide sous Windows

### Lancer l'application

Double-cliquez sur **DDI Prediction** sur le Bureau. Le raccourci démarre le
backend et le frontend s'ils ne sont pas déjà lancés, puis ouvre l'application
dans le navigateur.

- Interface : <http://localhost:3000>
- API et documentation interactive : <http://localhost:8001/docs>
- Vérification de l'API : <http://localhost:8001/health>

Le raccourci pointe vers [`OUVRIR_PROJET.bat`](./OUVRIR_PROJET.bat). S'il
manque, exécutez [`CREER_RACCOURCI_BUREAU.vbs`](./CREER_RACCOURCI_BUREAU.vbs)
pour le recréer.

### Première installation

Prérequis :

- Windows
- Python 3.12, accessible avec la commande `py -3.12`
- Node.js et npm, accessibles dans `PATH`

1. Double-cliquez sur [`INSTALLER.bat`](./INSTALLER.bat) et attendez la fin de
   l'installation des dépendances Python et JavaScript.
2. Double-cliquez sur **DDI Prediction** sur le Bureau, ou lancez
   [`OUVRIR_PROJET.bat`](./OUVRIR_PROJET.bat) depuis le dossier du projet.

Le lanceur vérifie les services sur les ports `8001` (API) et `3000`
(interface). Il réutilise les services déjà disponibles et ne libère pas les
ports en arrêtant d'autres processus. Si un service ne démarre pas, vérifiez
les fenêtres **DDI Backend** et **DDI Frontend** ainsi que les messages
d'erreur qui s'y affichent.

Pour lancer uniquement l'interface, utilisez [`FRONTEND.bat`](./FRONTEND.bat).
Le backend doit alors déjà fonctionner pour que les appels à l'API aboutissent.

## Comptes de démonstration

Le backend local de démonstration fournit les comptes suivants :

| Rôle | Identifiant | Mot de passe |
|---|---|---|
| Administrateur | `admin` | `admin123` |
| Médecin | `medecin` | `medecin123` |
| Chercheur | `chercheur` | `chercheur123` |

Ces identifiants sont réservés aux essais locaux. Ne rendez pas le serveur
accessible depuis Internet avec ces comptes par défaut. Dans le mode de
démonstration, les comptes et l'historique sont gérés en mémoire et ne sont
pas conçus comme un stockage persistant.

## Fonctionnalités

- Consultation et recherche de médicaments et de statistiques du jeu de données.
- Prédiction et exploration d'interactions, y compris pour plusieurs médicaments.
- Visualisation du graphe et des voisins d'un médicament.
- Pages dédiées au modèle GNN, à l'explicabilité et à l'inférence.
- Requêtes SPARQL et validation SHACL du graphe de connaissances.
- Pages sur les maladies, les comptes, l'historique et l'administration.
- Interface React/TypeScript et API REST FastAPI.

L'explicabilité GNN utilise des Integrated Gradients sur les dimensions latentes
du modèle. Elle est réservée aux comptes `admin` et `chercheur`. Au premier
accès aux pages GNN, le modèle et ses embeddings sont chargés ou entraînés en
arrière-plan; la page indique quand ils sont prêts. Cette initialisation peut
prendre une à deux minutes en mode local. Ce mode utilise cinq époques par
défaut (`GNN_SIMPLE_EPOCHS` dans `backend\.env`, configurable de 1 à 200);
un administrateur peut relancer l'entraînement avec `POST /api/gnn/train`.
Augmenter le nombre d'époques allonge le calcul et ne garantit pas de meilleures
performances; consultez les métriques réelles du modèle avant d'interpréter ses
prédictions. Les résultats décrivent le score du modèle et ne constituent pas une
explication causale ou clinique.

Le jeu de données OGBL-DDI référencé par le projet contient 4 267 médicaments.
Les résultats et les données de démonstration ne remplacent pas une validation
clinique.

## Développement

### Frontend

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 3000 --strictPort
```

Le proxy Vite transmet les requêtes `/api` à `http://localhost:8001`.

Vérification de production du frontend :

```powershell
cd frontend
npm run build
```

### Backend de démonstration

Dans une autre fenêtre PowerShell :

```powershell
cd backend
.\venv\Scripts\python.exe app_simple.py 8001
```

Si l'environnement virtuel n'existe pas, suivez plutôt la section
« Première installation ».

### Docker Compose

Une configuration Docker Compose est disponible dans
[`docker-compose.yml`](./docker-compose.yml). Elle définit le frontend, l'API,
MySQL et Apache Jena Fuseki. Pour l'utiliser, installez Docker Desktop, puis
exécutez à la racine du projet :

```powershell
docker compose up --build
```

Dans ce mode, l'interface est sur <http://localhost:3000>, l'API sur
<http://localhost:8000/docs>, Fuseki sur <http://localhost:3030> et MySQL sur
le port `3306`. Ces ports Docker sont distincts du mode local Windows, dont
l'API utilise le port `8001`.

## Organisation des dossiers

```text
backend/      API FastAPI, données, modèle, graphe RDF et scripts
frontend/     Interface React, TypeScript et Vite
docs/         Documentation et rapport technique
fuseki/       Configuration/données de l'endpoint SPARQL Fuseki
mysql/        Scripts d'initialisation MySQL pour Docker
```

## Limites et données locales

- Les fichiers de lancement Windows utilisent `backend/app_simple.py` pour le
  mode local de démonstration. Le backend modulaire est également présent dans
  `backend/app/`.
- Les fichiers de données et modèles locaux se trouvent notamment dans
  `backend/data/` et `backend/models/`.
- Les dépendances et la disponibilité des fonctions avancées peuvent varier
  selon l'environnement. Pour les détails de conception, consultez
  [`docs/REPORT.md`](./docs/REPORT.md).
- N'exposez pas le serveur de développement Vite ou l'API de démonstration sur
  un réseau public sans configuration et mesures de sécurité adaptées.
