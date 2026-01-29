# Démarrage du projet RAG Chatbot

## 📋 Vérification des prérequis

1. **Python 3.8+** installé
2. **Ollama** installé (https://ollama.ai)
3. **Le modèle Ollama** téléchargé : `ollama pull orca-mini`

## 🚀 Instructions de démarrage

### 1. Installation des dépendances

Depuis la racine du projet :
```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Préparation des données

Placez vos fichiers PDF et CSV dans le dossier `data/raw/` :
```
data/
  raw/
    document1.pdf
    document2.csv
```

### 3. Indexation des documents

Depuis le dossier `backend/` :
```powershell
python index_data.py
```

Cette commande :
- Lit tous les fichiers PDF et CSV du dossier `data/raw/`
- Extrait le texte et le découpe en passages
- Génère les embeddings avec SentenceTransformer
- Crée l'index FAISS dans `vector_db/`

⏱️ **Durée** : Quelques minutes selon la taille des documents

### 4. Démarrage du serveur Ollama

**Terminal 1** :
```powershell
ollama serve
```

### 5. Démarrage du serveur Flask

**Terminal 2**, depuis le dossier `backend/` :
```powershell
python app.py
```

L'API sera accessible à : `http://localhost:5000`

## 🧪 Test de l'API

**Terminal 3**, envoyez une requête test :

```powershell
$body = @{query="Votre question ici"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://localhost:5000/api/ask" -Method POST `
  -ContentType "application/json" -Body $body -UseBasicParsing | Select-Object -ExpandProperty Content | ConvertFrom-Json
```

## 📁 Structure des fichiers créés/restaurés

- ✅ `requirements.txt` - Dépendances Python
- ✅ `.env` - Variables d'environnement
- ✅ `backend/index_data.py` - Script d'indexation
- ✅ `backend/models/__init__.py` - Package Python
- ✅ `backend/routes/__init__.py` - Package Python
- ✅ `backend/utils/__init__.py` - Package Python
- ✅ `data/raw/` - Dossier pour documents source
- ✅ `vector_db/` - Dossier pour base de données vectorielle
- ✅ `.gitignore` - Fichiers à ignorer dans Git

## 🔧 Configuration

Modifiez `.env` ou `backend/config.py` pour changer :
- Le modèle Ollama (ORCA_MODEL)
- Le modèle d'embeddings (EMBEDDING_MODEL)
- Les chemins des fichiers

## ❓ Dépannage

- **Erreur "faiss.index not found"** : Exécutez d'abord `python index_data.py`
- **Erreur "Connexion refusée Ollama"** : Vérifiez que `ollama serve` est lancé
- **Erreur d'import** : Vérifiez que vous êtes dans l'environnement virtuel
