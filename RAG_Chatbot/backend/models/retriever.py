"""
Module Retriever

Rôle : Récupérer les passages pertinents pour une question donnée
Utilité : Cherche dans la base de données vectorielle FAISS les passages les plus similaires
          à la question posée par l'utilisateur. C'est le cœur du "R" dans "RAG" (Retrieval).

Workflow dans le RAG :
  Utilisateur pose une question
         ↓
  Retriever CONVERTIT la question en vecteur (embedding)
         ↓
  Retriever CHERCHE dans FAISS les passages les plus similaires
         ↓
  Retriever RETOURNE les 5 passages les plus pertinents
         ↓
  LLMModel utilise ces passages pour générer une réponse
"""

import faiss          # Bibliothèque pour recherche vectorielle rapide
import numpy as np    # Opérations sur tableaux numériques
import pickle         # Sérialisation des objets Python (pour charger les passages)
import os            # Opérations sur fichiers/chemins
from sentence_transformers import SentenceTransformer  # Génération d'embeddings
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config  # Configuration (chemins, modèles, etc.)


class Retriever:
    """
    Classe responsable de la récupération des passages pertinents.
    
    À quoi ça sert :
    - Charge l'index FAISS (base de données vectorielle)
    - Charge tous les passages originaux
    - Convertit les questions en vecteurs (embeddings)
    - Cherche les passages les plus similaires dans FAISS
    - Retourne les passages pertinents au LLMModel
    
    Analogie :
    - Si les passages sont des livres en bibliothèque,
    - Les embeddings sont comme des "résumés numériques" de chaque livre
    - FAISS est le moteur de recherche qui trouve les livres les plus similaires
    - Retriever est le bibliothécaire qui va chercher les bons livres
    """
    
    def __init__(self):
        """
        Initialise le Retriever en chargeant les ressources nécessaires.
        
        À quoi ça sert :
        - Charge le modèle d'embeddings (all-MiniLM-L6-v2)
        - Charge l'index FAISS (contient tous les vecteurs des passages)
        - Charge les passages originaux (le texte brut)
        
        Ces ressources ont été créées lors de l'indexation (index_data.py)
        """
        
        # ===== CHARGEMENT DU MODÈLE D'EMBEDDINGS =====
        # SentenceTransformer : convertit du texte en vecteurs numériques (embeddings)
        # all-MiniLM-L6-v2 : modèle léger et rapide, produit des vecteurs de 384 dimensions
        # C'est le MÊME modèle utilisé lors de l'indexation pour garantir la compatibilité
        self.model = SentenceTransformer(Config.MODEL_NAME)
        
        # ===== CHARGEMENT DE L'INDEX FAISS =====
        # FAISS (Facebook AI Similarity Search) : base de données vectorielle super rapide
        # self.index contient les embeddings de TOUS les passages indexés
        # Format : IndexFlatL2 = recherche par distance euclidienne
        # Fichier : vector_db/faiss.index (créé par index_data.py)
        self.index = faiss.read_index(Config.FAISS_INDEX_PATH)
        
        # ===== CHARGEMENT DES PASSAGES ORIGINAUX =====
        # Les passages sont le texte brut (pas les vecteurs)
        # On en a besoin pour retourner le texte à l'utilisateur et au LLMModel
        # Fichier : vector_db/passages.pkl (fichier sérialisé Python)
        # Structure : liste de strings, ex : ["Passage 1", "Passage 2", "Passage 3", ...]
        with open(Config.PASSAGES_PATH, 'rb') as f:
            self.passages = pickle.load(f)
    
    def retrieve(self, query, top_k=5):
        """
        Récupère les passages les plus pertinents pour une question donnée.
        
        À quoi ça sert :
        - Trouve les passages les plus similaires à la question de l'utilisateur
        - Retourne les top_k passages les plus pertinents (par défaut 5)
        - Fournit au LLMModel les informations nécessaires pour générer une réponse
        
        Processus étape par étape :
        1. Convertir la question en vecteur (embedding)
        2. Chercher dans FAISS les passages les plus similaires
        3. Récupérer les passages originaux correspondants
        4. Retourner les passages et les scores de similarité
        
        Paramètres :
            query (str) : La question posée par l'utilisateur
                         - Exemple : "Quelles sont les informations sur les volailles ?"
                         
            top_k (int) : Nombre de passages à retourner (par défaut 5)
                         - Plus top_k est grand, plus de contexte au LLMModel
                         - Plus top_k est petit, réponse plus rapide
        
        Retour :
            tuple : (retrieved_passages, distances)
            - retrieved_passages (list) : Liste de strings (texte des passages pertinents)
                                         Exemple : ["Passage 1", "Passage 2", "Passage 3", "Passage 4", "Passage 5"]
            - distances (array) : Scores de similarité (plus petit = plus similaire)
                                 Exemple : [0.45, 0.52, 0.61, 0.68, 0.75]
        
        Exemple d'utilisation :
            >>> retriever = Retriever()
            >>> query = "Quelles sont les informations sur les volailles ?"
            >>> passages, scores = retriever.retrieve(query, top_k=5)
            >>> print(passages[0])  # Le passage le plus pertinent
            >>> print(scores[0])    # Le score du passage le plus pertinent (0.45)
        """
        
        # ===== ÉTAPE 1 : CONVERTIR LA QUESTION EN VECTEUR =====
        # Utilise le même modèle SentenceTransformer que lors de l'indexation
        # Produit un vecteur de 384 dimensions (compatible avec all-MiniLM-L6-v2)
        # [query] = liste avec 1 élément car .encode() accepte une liste de strings
        query_embedding = self.model.encode([query])
        
        # ===== ÉTAPE 2 : CHERCHER DANS FAISS =====
        # self.index.search() cherche les top_k vecteurs les plus proches
        # np.array(...).astype('float32') = convertit au format attendu par FAISS
        # Retour :
        #   - distances : scores de similarité (distance euclidienne)
        #   - indices : positions des passages dans self.passages
        distances, indices = self.index.search(
            np.array(query_embedding).astype('float32'), 
            top_k
        )
        
        # ===== ÉTAPE 3 : RÉCUPÉRER LES PASSAGES ORIGINAUX =====
        # indices[0] = tableau des positions des top_k passages les plus similaires
        # Pour chaque position, récupère le texte original du passage
        # La condition "if i < len(self.passages)" évite les erreurs d'index out of range
        retrieved_passages = [
            self.passages[i] 
            for i in indices[0] 
            if i < len(self.passages)
        ]
        
        # ===== ÉTAPE 4 : RETOURNER LES RÉSULTATS =====
        # distances[0] = scores de similarité (plus petit = plus similaire)
        #   Exemple : [0.45, 0.52, 0.61, 0.68, 0.75]
        # retrieved_passages = liste des passages pertinents
        #   Exemple : ["Passage 1", "Passage 2", ...]
        return retrieved_passages, distances[0]