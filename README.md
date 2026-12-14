# RAG Book – Cloud Deployment

**Application intelligente de questions-réponses sur un livre PDF basée sur la technologie RAG (Retrieval-Augmented Generation), avec déploiement Docker et Kubernetes.**

Développé par **Zeineb Bouzerda** et **Marwa Abid**.

---

## 1. Présentation du projet

RAG Book est une application web permettant aux utilisateurs d'interroger le contenu d'un livre PDF en langage naturel.

Le système utilise une architecture RAG afin de rechercher les passages les plus pertinents dans le document avant de générer une réponse avec un modèle de langage (LLM).

L'objectif est de produire des réponses contextualisées, fondées sur le contenu du livre, avec des références aux sources et aux pages correspondantes.

Le projet intègre :

- Une API backend développée avec FastAPI.
- Une interface utilisateur développée avec React.
- Une base de données vectorielle ChromaDB.
- Le modèle Gemini Embeddings pour la vectorisation.
- Gemini pour la génération des réponses.
- La conteneurisation avec Docker et Docker Compose.
- L'orchestration avec Kubernetes et Minikube.
- Des tests automatisés et une évaluation de la recherche documentaire.

## 2. Architecture globale

Le système repose sur plusieurs composants qui communiquent entre eux :

```mermaid
flowchart TB
    U["Utilisateur"]
    UI["Frontend React"]
    API["Backend FastAPI"]
    RAG["Moteur RAG"]
    EMB["Gemini Embeddings"]
    DB[("ChromaDB")]
    LLM["Gemini LLM"]
    ANS["Réponse avec sources"]

    U --> UI
    UI <-->|"Requêtes HTTP"| API
    API --> RAG
    RAG --> EMB
    EMB -->|"Recherche vectorielle"| DB
    DB -->|"Chunks pertinents"| RAG
    RAG --> LLM
    LLM --> ANS
    ANS --> API
    API --> UI
```

## 3. Fonctionnement du système RAG

Le processus RAG se déroule en deux phases principales.

### 3.1. Phase d'indexation

1. Chargement du document PDF.
2. Extraction du contenu textuel.
3. Nettoyage et découpage du texte en chunks.
4. Génération des embeddings avec Gemini.
5. Stockage des vecteurs et des métadonnées dans ChromaDB.

```mermaid
flowchart TD
    A["Livre PDF"] --> B["Extraction du texte"]
    B --> C["Nettoyage et découpage en chunks"]
    C --> D["Génération des embeddings"]
    D --> E[("Collection ChromaDB")]
```

### 3.2. Phase de question-réponse

1. L'utilisateur pose une question.
2. La question est transformée en embedding.
3. ChromaDB recherche les passages les plus pertinents.
4. Le contexte récupéré est transmis au modèle Gemini.
5. Le modèle génère une réponse contextualisée.
6. L'application affiche la réponse et les sources correspondantes.

```mermaid
flowchart TD
    A["Question utilisateur"] --> B["Embedding de la question"]
    B --> C["Recherche vectorielle"]
    C --> D[("ChromaDB")]
    D --> E["Récupération des passages pertinents"]
    E --> F["Construction du contexte"]
    F --> G["Gemini LLM"]
    G --> H["Réponse générée"]
    H --> I["Affichage des sources et pages"]
```

## 4. Technologies utilisées

| Technologie | Rôle |
|---|---|
| Python 3.11 | Langage backend |
| FastAPI | Développement de l'API REST |
| React | Interface utilisateur |
| Vite | Serveur de développement et build frontend |
| ChromaDB | Base de données vectorielle |
| Gemini Embeddings | Transformation du texte en vecteurs |
| Gemini LLM | Génération des réponses |
| Docker | Conteneurisation |
| Docker Compose | Gestion des conteneurs |
| Kubernetes | Orchestration |
| Minikube | Cluster Kubernetes local |
| Pytest | Tests backend |
| Vitest | Tests frontend |
| Git / GitHub | Gestion du code source |

## 5. Configuration du projet

### 5.1. Paramètres RAG

Les principaux paramètres utilisés sont :

| Paramètre | Valeur |
|---|---|
| Collection ChromaDB | `book_gemini` |
| Modèle d'embedding | `gemini-embedding-001` |
| Modèle LLM | `gemini-3.5-flash-lite` |
| Nombre de résultats (`top_k`) | `8` |
| Score minimal | `0.25` |
| Taille des chunks | `800` |
| Overlap | `120` |

Ces paramètres contrôlent la segmentation du document et la quantité de contexte récupérée lors d'une recherche.

### 5.2. Structure du dépôt

```text
rag_book_cloud-deploiement_prj/
│
├── backend/
│   ├── app/
│   │   ├── config.py
│   │   ├── ingestion.py
│   │   ├── embeddings.py
│   │   ├── vectorstore.py
│   │   └── ...
│   ├── scripts/
│   │   └── index_book.py
│   ├── tests/
│   ├── data/
│   │   └── livre.pdf
│   ├── chroma_db/
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── Dockerfile
│
├── k8s/
│   ├── backend-deployment.yaml
│   ├── frontend-deployment.yaml
│   ├── services.yaml
│   ├── book-pvc.yaml
│   ├── chroma-pvc.yaml
│   └── data-transfer.yaml
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

Les dossiers `backend/data/` et `backend/chroma_db/` contiennent respectivement le document PDF et les données persistantes de ChromaDB. Ces données locales ne sont pas nécessairement toutes présentes dans le dépôt GitHub.

## 6. Installation et exécution locale

### Prérequis

- Python 3.11
- Node.js et npm
- Git
- Une clé API Gemini

### 6.1. Récupération du projet

```powershell
git clone https://github.com/Marwa-abid/rag_book_cloud-deploiement_prj.git
cd rag_book_cloud-deploiement_prj
```

### 6.2. Installation du backend

```powershell
cd backend

py -3.11 -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 6.3. Configuration du fichier `.env` du backend

Dans le dossier `backend`, créer un fichier nommé `.env`.

Exemple de configuration pour Gemini :

```env
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.5-flash-lite
LLM_API_KEY=VOTRE_CLE_API_GEMINI

EMBEDDING_MODEL=gemini-embedding-001

CHROMA_PATH=chroma_db
BOOK_PATH=data/livre.pdf
COLLECTION_NAME=book_gemini

CHUNK_SIZE=800
CHUNK_OVERLAP=120

TOP_K=8
MIN_SCORE=0.25

CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

Remplacer `VOTRE_CLE_API_GEMINI` par une véritable clé API Gemini.

**Important :** la variable `LLM_API_KEY` est utilisée pour l'accès à Gemini, notamment pour les embeddings. Ne jamais publier ce fichier `.env` sur GitHub.

### 6.4. Ajouter le document PDF

Placer le livre PDF dans :

```text
backend/data/livre.pdf
```

Si le dossier `data` n'existe pas, le créer.

Le fichier PDF utilisé doit correspondre au document que l'on souhaite indexer.

### 6.5. Indexation du PDF si la base est absente ou vide

Le projet contient un script d'indexation :

```text
backend/scripts/index_book.py
```

Depuis le dossier `backend`, avec l'environnement virtuel activé :

```powershell
python scripts/index_book.py data/livre.pdf
```

Le script effectue les opérations suivantes :

1. Extraction du texte et des pages du PDF.
2. Nettoyage du contenu.
3. Découpage en chunks.
4. Génération des embeddings Gemini.
5. Enregistrement des passages dans la collection `book_gemini` de ChromaDB.

Les passages déjà indexés sont détectés afin d'éviter de les ajouter une seconde fois.

### 6.6. Démarrage du backend

Toujours depuis le dossier `backend` :

```powershell
python -m uvicorn app.main:app --reload --port 9501
```

Adresses utiles :

- API : http://localhost:9501
- Documentation interactive : http://localhost:9501/docs
- Vérification de santé : http://localhost:9501/api/health

### 6.7. Installation du frontend

Dans un deuxième terminal, depuis la racine du projet :

```powershell
cd frontend
npm install
```

Créer un fichier `.env` dans le dossier `frontend` :

```env
VITE_API_URL=http://localhost:9501
```

Démarrer le frontend :

```powershell
npm run dev
```

Interface web :

http://localhost:5173

## 7. Tests et build du frontend

Depuis le dossier `frontend` :

### Exécuter les tests

```powershell
npm test
```

Cette commande exécute les tests frontend avec Vitest.

### Construire l'application

```powershell
npm run build
```

Cette commande génère la version de production dans le dossier `dist/`.

## 8. Conteneurisation avec Docker

Le projet utilise Docker pour construire et exécuter les services backend et frontend dans des conteneurs indépendants.

### Architecture Docker

```mermaid
flowchart TB
    U["Utilisateur"]

    subgraph DC["Docker Compose"]
        FE["Frontend React - Port 5173"]
        BE["Backend FastAPI - Port 9501"]
        CH[("ChromaDB persistante")]

        FE <-->|"HTTP"| BE
        BE <--> CH
    end

    U --> FE
    BE --> EXT["API Gemini"]
```

### Commandes Docker

Depuis la racine du projet :

Construire et démarrer les services :

```powershell
docker compose up --build -d
```

Vérifier les conteneurs :

```powershell
docker compose ps
```

Consulter les logs :

```powershell
docker compose logs -f
```

Arrêter les services :

```powershell
docker compose down
```

Le fichier `docker-compose.yml` utilise le fichier `backend/.env` et monte les dossiers `backend/chroma_db` et `backend/data` pour conserver les données.

## 9. Déploiement Kubernetes avec Minikube

Le projet intègre Kubernetes afin de déployer et gérer les composants de l'application dans un cluster local Minikube.

Les ressources Kubernetes comprennent :

- Deployments backend et frontend.
- Services Kubernetes.
- PersistentVolumeClaims (PVC).
- Stockage persistant pour le livre PDF et ChromaDB.
- Configuration du transfert des données.

### Architecture Kubernetes

```mermaid
flowchart TB
    USER["Utilisateur"]

    subgraph K["Cluster Kubernetes - Namespace rag-cloud"]
        SFE["Frontend Service"]
        SBE["Backend Service"]

        FE["Frontend Pod"]
        BE["Backend Pod"]

        PVC1[("Book PVC")]
        PVC2[("Chroma PVC")]

        SFE --> FE
        SBE --> BE
        FE --> SBE
        BE --> PVC1
        BE --> PVC2
    end

    USER --> SFE
    BE --> GEM["Gemini API"]
```

### Démarrage de Minikube

```powershell
minikube start --driver=docker
```

Vérifier le cluster :

```powershell
minikube status
kubectl get nodes
```

### Déploiement des ressources

Depuis la racine du projet :

```powershell
kubectl apply -f k8s/
```

Vérifier les ressources :

```powershell
kubectl get pods -n rag-cloud
kubectl get deployments -n rag-cloud
kubectl get services -n rag-cloud
kubectl get pvc -n rag-cloud
```

### Redémarrage du backend

```powershell
kubectl rollout restart deployment/rag-cloud-backend -n rag-cloud
```

Vérifier le déploiement :

```powershell
kubectl rollout status deployment/rag-cloud-backend -n rag-cloud
```

### Accès aux applications

Transfert du port backend :

```powershell
kubectl port-forward service/rag-cloud-backend 9501:9501 -n rag-cloud
```

Dans un autre terminal, transfert du port frontend :

```powershell
kubectl port-forward service/rag-cloud-frontend 5173:5173 -n rag-cloud
```

L'application est accessible via :

- Frontend : http://localhost:5173
- Backend : http://localhost:9501
- Documentation API : http://localhost:9501/docs

## 10. Tests backend et évaluation

### Tests backend

Depuis le dossier `backend`, avec l'environnement virtuel activé :

```powershell
python -m pytest
```

### Évaluation de la recherche

Un script d'évaluation permet de comparer les résultats de recherche pour plusieurs configurations de `top_k`, notamment :

- `top_k = 4`
- `top_k = 6`
- `top_k = 8`

Le script est disponible dans :

```text
backend/test_search.py
```

L'objectif est d'observer l'influence du nombre de passages récupérés sur la pertinence du contexte fourni au modèle.

### Vérification de l'API

```powershell
Invoke-RestMethod http://localhost:9501/api/health
```

Le service doit retourner un état de santé valide, le nombre de chunks indexés et les informations relatives au fournisseur LLM.

## 11. Gestion du stockage ChromaDB

ChromaDB assure la persistance des embeddings, des chunks et des métadonnées nécessaires à la recherche vectorielle.

La configuration Docker du projet utilise le chemin :

```text
backend/chroma_db/
```

À l'intérieur du conteneur backend, ce dossier est monté dans :

```text
/app/chroma_db
```

Le fichier SQLite principal est :

```text
backend/chroma_db/chroma.sqlite3
```

**Important :** il ne faut pas conserver uniquement le fichier SQLite si l'on souhaite sauvegarder ou déplacer une base ChromaDB. Il faut conserver l'ensemble du dossier `backend/chroma_db/`, y compris les éventuels fichiers et répertoires de données associés.

Le livre PDF doit également être disponible dans :

```text
backend/data/livre.pdf
```

En cas d'absence de la base ou de perte des données indexées, il est possible de reconstruire l'index avec le script :

```powershell
python scripts/index_book.py data/livre.pdf
```

Cette commande doit être exécutée depuis le dossier `backend`, avec les dépendances installées et le fichier `.env` correctement configuré.

## 12. Sécurité et bonnes pratiques

- Ne jamais publier les clés API dans le dépôt GitHub.
- Utiliser un fichier `.env` local et ne pas y stocker de secrets dans le dépôt.
- Exclure les environnements virtuels et les fichiers temporaires.
- Préserver les données persistantes de ChromaDB.
- Vérifier les volumes Docker et Kubernetes avant toute suppression.
- Contrôler les logs et l'état des services après chaque déploiement.

## 13. Améliorations possibles

- Ajouter une authentification utilisateur.
- Déployer l'application sur un environnement cloud.
- Ajouter un système de monitoring.
- Améliorer les métriques d'évaluation du retrieval.
- Ajouter le support de plusieurs documents PDF.
- Mettre en place une intégration et un déploiement continus (CI/CD).

## 14. Auteurs et remerciements

**Zeineb Bouzerda**  
**Marwa Abid**

Projet réalisé dans le cadre du cycle ingénieur en informatique.

Avec nos sincères remerciements à **Monsieur Mohammed AMEKSA** pour son encadrement, sa disponibilité et ses précieux conseils tout au long de la réalisation de ce projet.

---

**Dépôt GitHub :**  
https://github.com/Marwa-abid/rag_book_cloud-deploiement_prj
