# RAG Chatbot

Un chatbot basé sur Retrieval-Augmented Generation (RAG) qui récupère des informations depuis des documents PDF ou CSV et génère des réponses pertinentes en utilisant un modèle de langage local (Ollama).

## 🎯 Fonctionnement du RAG

Le système RAG fonctionne en 3 étapes :

1. **Indexation** : Les documents sont découpés en passages et convertis en vecteurs d'embeddings
2. **Récupération** : Quand vous posez une question, le système cherche les passages les plus pertinents
3. **Génération** : Un modèle de langage génère une réponse basée sur les passages récupérés

## 📁 Structure du projet

### Backend (`backend/`)

- **`app.py`** : Point d'entrée Flask, définit les routes HTTP
- **`config.py`** : Configuration centralisée (chemins, modèles, variables d'environnement)
- **`index_data.py`** : Script d'indexation - traite les PDF/CSV et crée l'index FAISS

#### `models/`
- **`retriever.py`** : Classe qui récupère les passages pertinents via FAISS
- **`llm_model.py`** : Classe qui génère les réponses avec Ollama (orca-mini)

#### `routes/`
- **`ask.py`** : Endpoint `/api/ask` - combine le retriever et le LLM

#### `utils/`
- **`pdf_to_text.py`** : Extraction de texte depuis PDF avec PyMuPDF
- **`preprocess.py`** : Nettoyage et découpage du texte en passages

### Données (`data/`)

- **`raw/`** : Fichiers source (PDF, CSV)
  - `JRA2009-49.pdf` : Document PDF indexé
  - `Recensement_général_de_l'agriculture_2020-Volailles.csv.csv` : Données CSV

### Base de données vectorielle (`vector_db/`)

- **`faiss.index`** : Index FAISS contenant les embeddings des passages
- **`passages.pkl`** : Passages d'origine (texte brut) correspondant aux vecteurs

### Configuration

- **`.env`** : Variables d'environnement (clé API, modèles)
- **`requirements.txt`** : Dépendances Python

## 🚀 Installation

### 1. Clonez et configurez l'environnement

```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Installez les dépendances

```bash
pip install -r requirements.txt
```

Les dépendances principales :
- **Flask** : serveur web
- **sentence-transformers** : génération d'embeddings
- **faiss-cpu** : recherche vectorielle rapide
- **PyMuPDF** : extraction PDF
- **requests** : appels HTTP vers Ollama

### 3. Installez Ollama et le modèle

```bash
# Téléchargez Ollama depuis https://ollama.ai
ollama pull orca-mini
ollama serve
```

## 📊 Workflow du RAG

### Phase 1 : Indexation (une seule fois)

```
1. pdf_to_text.py
   ↓
   Extrait le texte des PDF
   
2. preprocess.py
   ↓
   Nettoie et découpe en passages (~200 caractères)
   
3. SentenceTransformer (all-MiniLM-L6-v2)
   ↓
   Convertit chaque passage en vecteur (384 dimensions)
   
4. FAISS IndexFlatL2
   ↓
   Stocke les vecteurs pour recherche rapide
   
5. passages.pkl
   ↓
   Sauvegarde le texte original pour référence
```

Exécutez : `python backend/index_data.py`

### Phase 2 : Requête utilisateur

```
Question : "Quelles sont les informations sur les volailles ?"
   ↓
SentenceTransformer (même modèle)
   ↓
Convertit la question en vecteur
   ↓
FAISS search (top-5)
   ↓
Récupère les 5 passages les plus similaires
   ↓
Contexte : "Passage 1... Passage 2... etc"
   ↓
Prompt : "Context: {contexte}\n\nQuestion: {question}\n\nAnswer:"
   ↓
Ollama (orca-mini) génère la réponse
   ↓
Réponse : "Les volailles incluent... [généré par le modèle]"
```

## 💻 Utilisation

### 1. Démarrez les services

**Terminal 1 - Ollama** :
```powershell
ollama serve
```

**Terminal 2 - Flask** (depuis `backend/`) :
```powershell
..\venv\Scripts\python.exe app.py
```

### 2. Testez l'API

```powershell
$body = @{query="Quelles sont les informations sur les volailles?"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://localhost:5000/api/ask" -Method POST `
  -ContentType "application/json" -Body $body -UseBasicParsing
```

### Réponse

```json
{
  "answer": "Les volailles incluent les poules, canards, dindes...",
  "sources": [
    "Passage 1 du document...",
    "Passage 2 du document...",
    "..."
  ],
  "distances": [0.45, 0.52, 0.61, ...]
}
```

## 🔧 Configuration

Modifiez `.env` pour changer :
- Le modèle Ollama (`ORCA_MODEL`)
- La clé API (si OpenAI au lieu d'Ollama)

Modifiez `config.py` pour changer :
- Le modèle d'embeddings
- Les chemins des fichiers
- Le timeout des requêtes

## 📈 Améliorations possibles

- [ ] Ajouter un frontend web
- [ ] Gérer plusieurs langues
- [ ] Améliorer le chunking des textes
- [ ] Ajouter une base de données pour historique
- [ ] Déployer sur un serveur cloud

## 📝 Licence

MIT