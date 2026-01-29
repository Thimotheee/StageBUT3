"""
Module ask.py (Route Flask)

Rôle : Endpoint HTTP qui reçoit les questions des utilisateurs et retourne les réponses
Utilité : Point de terminaison /api/ask qui coordonne le Retriever et le LLMModel
          pour implémenter le pipeline RAG complet.

Workflow de la requête :
  Utilisateur envoie une requête POST à /api/ask avec une question
         ↓
  ask() récupère la question
         ↓
  Retriever cherche les 5 passages les plus pertinents
         ↓
  LLMModel génère une réponse basée sur ces passages
         ↓
  Réponse retournée au format JSON à l'utilisateur
"""

from flask import Blueprint, request, jsonify  # Framework web Flask
from models.retriever import Retriever          # Classe pour chercher les passages
from models.llm_model import LLMModel           # Classe pour générer les réponses

# ===== CRÉATION DU BLUEPRINT =====
# Blueprint = groupe de routes Flask
# url_prefix='/api' = toutes les routes seront prefixées par /api
# Exemple : la route '/ask' devient '/api/ask'
ask_bp = Blueprint('ask', __name__, url_prefix='/api')

# ===== INITIALISATION DES MODÈLES =====
# Ces objets sont créés UNE SEULE FOIS au démarrage du serveur
# Puis réutilisés pour chaque requête (plus efficace)
retriever = Retriever()  # Charge l'index FAISS et les passages
llm = LLMModel()         # Configure la connexion à Ollama


@ask_bp.route('/ask', methods=['POST'])
def ask():
    """
    Endpoint HTTP POST : /api/ask
    
    À quoi ça sert :
    - Reçoit une requête JSON avec une question
    - Orchestre le pipeline RAG (Retrieval + Generation)
    - Retourne la réponse générée + les sources utilisées
    
    Requête attendue (JSON) :
        {
            "query": "Quelles sont les informations sur les volailles ?"
        }
    
    Réponse retournée (JSON) :
        {
            "answer": "Les volailles incluent les poules, canards...",
            "sources": ["Passage 1", "Passage 2", ...],
            "distances": [0.45, 0.52, 0.61, ...]
        }
    
    Codes HTTP :
        - 200 : Succès, réponse générée
        - 400 : Erreur client (query manquante)
        - 500 : Erreur serveur (Ollama inaccessible, etc.)
    """
    
    # ===== ÉTAPE 1 : RÉCUPÉRER LA QUESTION =====
    # request.get_json() parse le JSON de la requête POST
    # data.get('query', '') récupère le champ 'query' (défaut : chaîne vide si absent)
    data = request.get_json()
    query = data.get('query', '')
    
    # ===== ÉTAPE 2 : VALIDER L'ENTRÉE =====
    # Vérifie que la question n'est pas vide
    # Si vide, retourne une erreur 400 (Bad Request)
    if not query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        # ===== ÉTAPE 3 : RÉCUPÉRER LES PASSAGES PERTINENTS (RETRIEVAL) =====
        # retriever.retrieve(query, top_k=5) cherche les 5 passages les plus similaires
        # passages = liste de strings (texte des passages)
        #   Exemple : ["Passage 1 sur les volailles", "Passage 2 sur les volailles", ...]
        # distances = scores de similarité (plus petit = plus similaire)
        #   Exemple : [0.45, 0.52, 0.61, 0.68, 0.75]
        passages, distances = retriever.retrieve(query, top_k=5)
        
        # ===== ÉTAPE 4 : CRÉER LE CONTEXTE =====
        # Combine tous les passages en une seule chaîne de caractères
        # "\n\n".join(passages) = sépare les passages par deux retours à la ligne
        # Exemple de contexte généré :
        #   "Passage 1 sur les volailles
        #    
        #    Passage 2 sur les volailles
        #    
        #    Passage 3 sur les volailles"
        context = "\n\n".join(passages)
        
        # ===== ÉTAPE 5 : GÉNÉRER LA RÉPONSE (GENERATION) =====
        # llm.generate_response(context, query) envoie le contexte + la question à Ollama
        # Ollama (orca-mini) génère une réponse cohérente basée sur le contexte
        # Exemple de réponse : "Les volailles sont des oiseaux domestiques..."
        response = llm.generate_response(context, query)
        
        # ===== ÉTAPE 6 : RETOURNER LES RÉSULTATS =====
        # Retourne une réponse JSON avec :
        #   - answer : la réponse générée par le LLM
        #   - sources : les passages trouvés (pour traçabilité)
        #   - distances : scores de similarité de chaque passage
        # distances.tolist() convertit le numpy array en liste Python (sérialisable en JSON)
        return jsonify({
            'answer': response,                    # La réponse générée
            'sources': passages,                   # Les passages utilisés comme contexte
            'distances': distances.tolist()        # Les scores de similarité
        })
    
    except Exception as e:
        # ===== GESTION DES ERREURS =====
        # Si une exception se produit (Ollama inaccessible, erreur FAISS, etc.)
        # Retourne un message d'erreur 500 (Internal Server Error)
        # str(e) = message d'erreur détaillé pour debug
        # Erreurs possibles :
        #   - ConnectionError : Ollama n'est pas accessible
        #   - FileNotFoundError : Index FAISS ou passages manquants
        #   - Timeout : Ollama met trop de temps à répondre
        return jsonify({'error': str(e)}), 500