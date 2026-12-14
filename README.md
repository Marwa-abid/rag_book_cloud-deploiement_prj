# RAG Book – Cloud Deployment

**Application intelligente de questions-réponses sur un livre PDF basée sur la technologie RAG (Retrieval-Augmented Generation), avec déploiement Docker et Kubernetes.**

Développé par **Zeineb Bouzerda** et **Marwa Abid**.

---

## 1. Présentation du projet

RAG Book est une application web permettant aux utilisateurs d'interroger le contenu d'un livre PDF en langage naturel.

Le système utilise une architecture RAG afin de rechercher les passages les plus pertinents dans le document avant de générer une réponse avec un modèle de langage (LLM).

L'objectif est de produire des réponses contextualisées, fondées sur le contenu du livre, avec des références aux sources et aux pages correspondantes.

Le projet intègre également :
- Une API backend développée avec FastAPI.
- Une interface utilisateur développée avec React.
- Une base de données vectorielle ChromaDB.
- Les embeddings Gemini.
- Un modèle de langage Gemini pour la génération des réponses.
- La conteneurisation avec Docker.
- L'orchestration avec Kubernetes et Minikube.
- Des tests et une évaluation de la qualité de la recherche documentaire.

## 2. Architecture globale

Le système repose sur une architecture composée de plusieurs couches :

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
3. Découpage du texte en chunks.
4. Génération des embeddings.
5. Stockage des vecteurs et des métadonnées dans ChromaDB.

```mermaid
flowchart TD
    A["Livre PDF"] --> B["Extraction du texte"]
    B --> C["Découpage en chunks"]
    C --> D["Génération des embeddings"]
    D --> E[("ChromaDB")]
```

### 3.2. Phase de question-réponse

1. L'utilisateur pose une question.
2. La question est transformée en embedding.
3. ChromaDB recherche les chunks les plus pertinents.
4. Le contexte récupéré est transmis au modèle Gemini.
5. Le modèle génère une réponse contextualisée.
6. L'application affiche la réponse et les sources.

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
| FastAPI | API REST |
| React | Interface utilisateur |
| ChromaDB | Base de données vectorielle |
| Gemini Embeddings | Transformation du texte en vecteurs |
| Gemini LLM | Génération des réponses |
| Docker | Conteneurisation |
| Docker Compose | Gestion des conteneurs |
| Kubernetes | Orchestration |
| Minikube | Cluster Kubernetes local |
| Pytest | Tests automatisés |
| Git / GitHub | Gestion du code source |

## 5. Configuration du projet

### Paramètres RAG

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

Ces paramètres permettent de contrôler la segmentation du document et la quantité de contexte récupérée lors d'une recherche.

### Structure du dépôt

```text
rag_book_cloud-deploiement_prj/
│
├── backend/
│   ├── app/
│   ├── tests/
│   ├── scripts/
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
├── chroma_db/
│   └── chroma.sqlite3
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

*Remarque : cette arborescence présente les principaux composants du projet. Certains fichiers peuvent être organisés différemment selon la version du dépôt.*

## 6. Installation et exécution locale

### Prérequis

- Python 3.11
- Node.js
- npm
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

Configurez les variables d'environnement nécessaires dans le fichier `.env`, notamment la clé API Gemini, le fournisseur LLM et les paramètres de l'application.

Ne publiez jamais votre clé API sur GitHub.

Démarrer le backend :

```powershell
python -m uvicorn app.main:app --reload --port 9501
```

API :

`http://localhost:9501`

Documentation interactive :

`http://localhost:9501/docs`

Vérification de santé :

`http://localhost:9501/api/health`

### 6.3. Installation du frontend

Dans un deuxième terminal :

```powershell
cd frontend

npm install
```

Configurer le fichier `.env` avec l'adresse de l'API :

```env
VITE_API_URL=http://localhost:9501
```

Démarrer React :

```powershell
npm run dev
```

Interface web :

`http://localhost:5173`

## 7. Conteneurisation avec Docker

Le projet utilise Docker pour construire et exécuter les services backend et frontend dans des conteneurs indépendants.

### Architecture Docker

```mermaid
flowchart TB
    U["Utilisateur"]
    subgraph DC["Docker Compose"]
        FE["Frontend React<br/>Port 5173"]
        BE["Backend FastAPI<br/>Port 9501"]
        CH[("ChromaDB")]
        FE <-->|"HTTP"| BE
        BE <--> CH
    end
    U --> FE
    BE --> EXT["API Gemini"]
```

### Commandes Docker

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

## 8. Déploiement Kubernetes avec Minikube

Le projet intègre Kubernetes afin de déployer et gérer les différents composants de l'application dans un cluster local Minikube.

Les ressources Kubernetes comprennent :
- Deployments backend et frontend.
- Services Kubernetes.
- PersistentVolumeClaims (PVC).
- Stockage persistant pour le livre et ChromaDB.
- Configuration du transfert des données.

### Architecture Kubernetes

```mermaid
flowchart TB
    USER["Utilisateur"]
    subgraph K["Cluster Kubernetes - Namespace rag-cloud"]
        SFE["Frontend Service"]
        SBE["Backend Service"]
        subgraph D["Deployments"]
            FE["Frontend Pod"]
            BE["Backend Pod"]
        end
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
kubectl rollout restart deployment/backend -n rag-cloud
```

Vérifier le déploiement :

```powershell
kubectl rollout status deployment/backend -n rag-cloud
```

### Accès aux applications

Transfert du port backend :

```powershell
kubectl port-forward service/backend 9501:9501 -n rag-cloud
```

Transfert du port frontend, dans un autre terminal :

```powershell
kubectl port-forward service/frontend 5173:5173 -n rag-cloud
```

L'application est accessible via :

- Frontend : `http://localhost:5173`
- Backend : `http://localhost:9501`
- Documentation API : `http://localhost:9501/docs`

## 9. Tests et évaluation

Le projet intègre des tests automatisés pour vérifier le fonctionnement des composants et la qualité du système de recherche.

### Tests backend

```powershell
python -m pytest
```

### Évaluation de la recherche

Un script d'évaluation permet de comparer les résultats de recherche pour plusieurs configurations de `top_k`, notamment :

- `top_k = 4`
- `top_k = 6`
- `top_k = 8`

L'objectif est d'observer l'influence du nombre de passages récupérés sur la pertinence du contexte fourni au modèle.

Le script d'évaluation est disponible dans :

`backend/test_search.py`

### Vérification de l'API

```powershell
Invoke-RestMethod http://localhost:9501/api/health
```

Le service doit retourner un état de santé valide et les informations relatives au fournisseur LLM et au nombre de chunks indexés.

## 10. Gestion du stockage ChromaDB

ChromaDB assure la persistance des embeddings, des chunks et des métadonnées nécessaires à la recherche vectorielle.

Le projet utilise une base persistante associée à la collection `book_gemini`.

Le fichier SQLite principal est :

`chroma.sqlite3`

**Important :** pour utiliser la base sur un autre environnement, il faut également conserver les fichiers de données associés et vérifier que la collection et les embeddings sont compatibles avec la configuration du projet.

En cas d'absence de données ou de changement de configuration, la base peut être reconstruite à partir du document PDF source et du script d'indexation du projet.

## 11. Sécurité et bonnes pratiques

- Ne jamais publier les clés API dans le dépôt GitHub.
- Utiliser un fichier `.env` local et un `.env.example` sans secrets.
- Exclure les environnements virtuels et les fichiers temporaires.
- Préserver les données persistantes de ChromaDB.
- Vérifier les volumes Docker et Kubernetes avant toute suppression.
- Contrôler les logs et l'état des services après chaque déploiement.

## 12. Améliorations possibles

- Ajouter une authentification utilisateur.
- Déployer l'application sur un environnement cloud.
- Ajouter un système de monitoring.
- Améliorer les métriques d'évaluation du retrieval.
- Ajouter le support de plusieurs documents PDF.
- Mettre en place une intégration et un déploiement continus (CI/CD).

## 13. Auteurs

**Zeineb Bouzerda**  
**Marwa Abid**

Projet réalisé dans le cadre du cycle ingénieur en informatique.

Avec nos remerciements à **MonsieurMohammed AMEKSA** pour son encadrement et ses conseils.

---

**Dépôt GitHub :**  
https://github.com/Marwa-abid/rag_book_cloud-deploiement_prj

