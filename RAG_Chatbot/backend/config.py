"""
Module config.py

Rôle : Centralise toute la configuration de l'application
Utilité : Stocke les chemins, modèles et variables d'environnement en un seul endroit
          Évite de hardcoder les valeurs dans le code
          Permet de changer la configuration sans modifier le code
"""

import os                    # Opérations sur fichiers/chemins
from dotenv import load_dotenv  # Charge les variables depuis .env


# ===== CHARGER LES VARIABLES D'ENVIRONNEMENT =====
"""
load_dotenv() lit le fichier .env et charge les variables en mémoire

À quoi ça sert :
- Charge les variables sensibles depuis .env (clés API, identifiants, etc.)
- Les variables sont accessibles via os.getenv('NOM_VARIABLE')
- Évite de stocker les secrets dans le code source

Chemin du fichier .env :
os.path.dirname(os.path.dirname(__file__))
  - __file__ = chemin de config.py (c:\...\backend\config.py)
  - dirname(__file__) = parent = backend/
  - dirname(dirname(__file__)) = parent du parent = racine du projet/
  - Donc le .env est cherché à la racine du projet : c:\...\RAG_Chatbot\.env

Variables chargées :
  - OPENAI_API_KEY : clé API OpenAI (ou non utilisée avec Ollama)
  - LLM_MODEL : modèle à utiliser (gpt-3.5-turbo ou orca-mini)
"""
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))


class Config:
    """
    Classe Config : contient toute la configuration centralisée
    
    À quoi ça sert :
    - Un seul endroit pour stocker les paramètres
    - Accessible depuis toute l'application via : from config import Config
    - Facile à modifier : il suffit de changer une ligne ici
    - Facilite les tests : on peut créer des Config différentes (Dev, Test, Prod)
    """
    
    # ===== CONFIGURATION DE L'API =====
    
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    """
    Clé API OpenAI (chargée depuis .env)
    
    À quoi ça sert :
    - Authentification auprès du service OpenAI
    - Non utilisée avec Ollama (modèle local)
    - Stocker dans .env pour sécurité (pas dans le code source)
    
    Exemple : 'sk-proj-kfRY2pQDGICdZlTK...'
    """
    
    LLM_MODEL = os.getenv('LLM_MODEL', 'gpt-3.5-turbo')
    """
    Modèle de langage à utiliser (chargé depuis .env)
    
    À quoi ça sert :
    - Spécifie quel modèle utiliser pour générer les réponses
    - Valeurs possibles : 'gpt-3.5-turbo', 'gpt-4', 'orca-mini', 'mistral', etc.
    - 'gpt-3.5-turbo' = défaut si .env ne le spécifie pas
    
    Utilisé par :
    - llm_model.py : self.model = Config.LLM_MODEL
    
    Exemple : 'orca-mini' (modèle local via Ollama)
    """
    
    MODEL_NAME = 'all-MiniLM-L6-v2'
    """
    Modèle d'embeddings (conversion texte → vecteurs)
    
    À quoi ça sert :
    - Convertit du texte en vecteurs numériques (embeddings)
    - all-MiniLM-L6-v2 = modèle léger et rapide (384 dimensions)
    - DOIT être le même modèle utilisé lors de l'indexation (index_data.py)
    
    Utilisé par :
    - retriever.py : self.model = SentenceTransformer(Config.MODEL_NAME)
    - preprocess.py (implicitement via retriever)
    
    Alternatives :
    - 'all-mpnet-base-v2' : plus puissant mais plus lent
    - 'all-MiniLM-L6-v2' : rapide et bon équilibre (recommandé)
    """
    
    # ===== CHEMINS DES FICHIERS =====
    
    FAISS_INDEX_PATH = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 
        'vector_db', 
        'faiss.index'
    )
    """
    Chemin vers l'index FAISS (base de données vectorielle)
    
    À quoi ça sert :
    - Stocke tous les embeddings des passages
    - Créé par index_data.py lors de l'indexation
    - Chargé par retriever.py pour la recherche
    
    Chemin construit :
    os.path.dirname(os.path.dirname(__file__)) = racine du projet
    + 'vector_db' = dossier vector_db
    + 'faiss.index' = nom du fichier
    
    Chemin complet : c:\...\RAG_Chatbot\vector_db\faiss.index
    
    Utilisé par :
    - retriever.py : self.index = faiss.read_index(Config.FAISS_INDEX_PATH)
    
    Fichier créé par : index_data.py
    """
    
    PASSAGES_PATH = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 
        'vector_db', 
        'passages.pkl'
    )
    """
    Chemin vers les passages sérialisés (texte original)
    
    À quoi ça sert :
    - Stocke le texte brut des passages (pas les vecteurs)
    - Créé par index_data.py lors de l'indexation
    - Chargé par retriever.py pour récupérer le texte des passages trouvés
    
    Format :
    - .pkl = pickle = format sérialisé Python
    - Contient une liste de strings : ["Passage 1", "Passage 2", ...]
    
    Chemin complet : c:\...\RAG_Chatbot\vector_db\passages.pkl
    
    Utilisé par :
    - retriever.py : self.passages = pickle.load(open(Config.PASSAGES_PATH))
    
    Fichier créé par : index_data.py
    """
    
    DATA_RAW_PATH = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 
        'data', 
        'raw'
    )
    """
    Chemin vers le dossier contenant les documents bruts (PDF, CSV)
    
    À quoi ça sert :
    - Stocke tous les fichiers source : PDF et CSV
    - index_data.py lit tous les fichiers de ce dossier
    - Aucun fichier n'est modifié, c'est un stockage en lecture seule
    
    Chemin complet : c:\...\RAG_Chatbot\data\raw
    
    Utilisé par :
    - index_data.py : charge_documents()
    """
    
    VECTOR_DB_PATH = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), 
        'vector_db'
    )
    """
    Chemin vers le dossier contenant la base de données vectorielle
    
    À quoi ça sert :
    - Stocke l'index FAISS et les passages sérialisés
    - Créé par index_data.py lors de l'indexation
    - Chargé par retriever.py lors de chaque requête
    
    Contenu :
    - faiss.index : index vectoriel FAISS
    - passages.pkl : passages sérialisés
    
    Chemin complet : c:\...\RAG_Chatbot\vector_db
    
    Utilisé par :
    - index_data.py : sauvegarde des fichiers
    - retriever.py : chargement des fichiers
    """
    
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
    """
    Modèle d'embeddings (depuis .env ou valeur par défaut)
    
    À quoi ça sert :
    - Spécifie quel modèle SentenceTransformer utiliser
    - Utilisé par index_data.py et retriever.py
    - DOIT être identique dans les deux pour la compatibilité
    
    Valeur par défaut : 'all-MiniLM-L6-v2' (léger et rapide)
    """
    
    # ===== PARAMÈTRES DE L'APPLICATION =====
    
    DEBUG = True
    """
    Mode debug de Flask
    
    À quoi ça sert :
    - DEBUG=True : rechargement automatique si fichiers modifiés
    - DEBUG=True : affichage détaillé des erreurs
    - DEBUG=True : debugger Flask activé
    
    Utilisation :
    - app.run(debug=app.config['DEBUG']) dans app.py
    
    ⚠️ IMPORTANT :
    - DEBUG=True SEULEMENT en développement
    - DEBUG=False obligatoire en production
    - Mode debug expose les erreurs sensibles aux clients
    
    Développement : DEBUG=True
    Production : DEBUG=False
    """