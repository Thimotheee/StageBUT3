"""
Module LLMModel

Rôle : Générer les réponses finales du chatbot RAG
Utilité : Prend le contexte (passages) trouvés par le Retriever et une question,
          puis génère une réponse cohérente en utilisant un modèle de langage local (Ollama).

Workflow dans le RAG :
  Utilisateur pose une question
         ↓
  Retriever récupère 5 passages pertinents
         ↓
  LLMModel COMBINE le contexte + la question
         ↓
  LLMModel envoie au serveur Ollama
         ↓
  Ollama génère une réponse avec orca-mini
         ↓
  Réponse retournée à l'utilisateur
"""

import requests
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


class LLMModel:
    """
    Classe responsable de la génération de réponses en utilisant un modèle de langage local.
    
    Cette classe communique avec Ollama (un serveur de modèles locaux) pour générer
    des réponses basées sur un contexte et une question donnés.
    
    Utilité : Génère les réponses du chatbot RAG en fonction des passages récupérés par le Retriever.
    """
    
    def __init__(self):
        """
        Initialise le modèle LLM.
        
        À quoi ça sert :
        - Prépare la connexion au serveur Ollama
        - Configure le modèle à utiliser (orca-mini)
        - Définit l'URL de l'API pour envoyer les requêtes
        
        Attributs :
            self.model (str) : Nom du modèle Ollama à utiliser ("orca-mini")
                              - Plus léger et rapide que "mistral" ou "neural-chat"
                              
            self.ollama_url (str) : URL du serveur Ollama local 
                                   - http://localhost:11434/api/generate
                                   - C'est le point de terminaison qui génère les réponses
        """
        self.model = "mistral"  # Modèle plus léger et rapide
        self.ollama_url = "http://localhost:11434/api/generate"
    
    def generate_response(self, context, query):
        """
        Génère une réponse basée sur un contexte et une question.
        
        À quoi ça sert :
        - Combine les passages pertinents (contexte) avec la question de l'utilisateur
        - Envoie le tout au modèle orca-mini via Ollama
        - Récupère et retourne la réponse générée
        
        Processus étape par étape :
        1. Construire un prompt structuré avec le contexte et la question
           Format : "Context: {passages retrouvés}\n\nQuestion: {question}\n\nAnswer:"
        2. Envoyer le prompt au serveur Ollama via une requête HTTP POST
        3. Attendre que le modèle orca-mini génère une réponse (jusqu'à 10 minutes)
        4. Récupérer la réponse générée ou retourner un message d'erreur
        
        Paramètres :
            context (str) : Les passages pertinents retrouvés par le Retriever
                           - Exemple : "Les volailles incluent les poules, canards..."
                           - C'est le résultat de la recherche vectorielle FAISS
                           - Peut contenir 1 à 5 passages selon top_k
                           
            query (str) : La question posée par l'utilisateur
                         - Exemple : "Quelles sont les informations sur les volailles ?"
                         - C'est ce que l'utilisateur a envoyé via /api/ask
        
        Retour :
            str : La réponse générée par le modèle orca-mini
                 - Exemple : "Les volailles sont des oiseaux domestiques comme les poules, les canards..."
                 - Ou un message d'erreur si quelque chose s'est mal passé
        
        Exemple d'utilisation :
            >>> llm = LLMModel()
            >>> context = "Les volailles incluent les poules et les canards..."
            >>> query = "Quelles sont les volailles ?"
            >>> réponse = llm.generate_response(context, query)
            >>> print(réponse)
            # Affiche la réponse générée par orca-mini
        """
        
        # ===== ÉTAPE 1 : CONSTRUIRE LE PROMPT =====
        # Crée un prompt structuré au format : "Context: ... Question: ... Answer:"
        # Ce format aide le modèle à comprendre qu'il doit générer une réponse basée sur le contexte
        prompt = f"Context: {context}\n\nQuestion: {query}\n\nAnswer:"
        
        try:
            # ===== ÉTAPE 2 : ENVOYER LA REQUÊTE À OLLAMA =====
            # Effectue une requête HTTP POST au serveur Ollama
            response = requests.post(
                self.ollama_url,  # URL du serveur Ollama : http://localhost:11434/api/generate
                json={
                    "model": self.model,           # Utilise le modèle orca-mini
                    "prompt": prompt,              # Le prompt structuré construit ci-dessus
                    "stream": False                # Récupère la réponse COMPLÈTE d'un coup (pas de streaming)
                },
                timeout=120  # 10 minutes (600 secondes) pour laisser le temps au modèle de générer la réponse
                            # (orca-mini peut être lent, surtout la première fois)
            )
            
            # ===== ÉTAPE 3 : VÉRIFIER QUE LA REQUÊTE A RÉUSSI =====
            # Vérifie que la requête s'est bien déroulée (code HTTP 200)
            # Si erreur (404, 500, etc.), génère une exception
            response.raise_for_status()
            
            # ===== ÉTAPE 4 : RETOURNER LA RÉPONSE =====
            # Extrait la réponse du modèle depuis le JSON retourné par Ollama
            # Format de réponse : {"response": "La réponse générée...", ...}
            return response.json().get("response", "Pas de réponse")
            
        except Exception as e:
            # ===== GESTION DES ERREURS =====
            # En cas d'erreur (connexion échouée, timeout, Ollama non accessible, etc.)
            # Retourne un message d'erreur au lieu de crasher
            # Erreurs possibles :
            # - ConnectionError : Ollama n'est pas lancé
            # - Timeout : Ollama met trop de temps à répondre
            # - JSONDecodeError : Réponse invalide du serveur
            return f"Erreur : {str(e)}"