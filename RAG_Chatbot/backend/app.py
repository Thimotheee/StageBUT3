"""
Module app.py

Rôle : Point d'entrée principal de l'application Flask
Utilité : Configure et démarre le serveur web qui expose les endpoints du RAG Chatbot
          Enregistre toutes les routes (endpoints) disponibles
          Gère les requêtes HTTP des clients

Workflow :
  1. Au démarrage, crée l'application Flask
  2. Active CORS pour accepter les requêtes cross-origin
  3. Charge la configuration (modèles, chemins, debug mode)
  4. Enregistre les routes (endpoints)
  5. Démarre le serveur sur http://localhost:5000
  6. En attente de requêtes HTTP des clients
"""

from flask import Flask, jsonify          # Framework web Flask
from flask_cors import CORS               # Gère les requêtes cross-origin (CORS)
from config import Config                 # Configuration de l'application
from routes.ask import ask_bp             # Blueprint contenant la route /api/ask




# ===== CRÉATION DE L'APPLICATION FLASK =====
"""
Flask(__name__) crée une application Flask

À quoi ça sert :
- Initialise l'application web
- __name__ = module name automatique (permet Flask de trouver les ressources)
- app sera l'objet principal qui gère toutes les requêtes HTTP
"""
app = Flask(__name__)

# ===== ACTIVATION DE CORS =====
"""
CORS(app) active Cross-Origin Resource Sharing

À quoi ça sert :
- Permet aux clients (frontend) de domaines différents d'accéder à l'API
- Ajoute les headers HTTP nécessaires pour accepter les requêtes cross-origin
- Sans CORS, un frontend http://localhost:3000 ne pourrait pas appeler http://localhost:5000
- Important pour les applications web modernes (frontend séparé du backend)

Exemple de requête bloquée sans CORS :
  Frontend (http://localhost:3000) → Backend (http://localhost:5000)
  ❌ Bloquée par le navigateur (Same-Origin Policy)

Avec CORS activé :
  Frontend (http://localhost:3000) → Backend (http://localhost:5000)
  ✓ Acceptée (headers CORS présents)
"""
CORS(app)

# ===== CHARGEMENT DE LA CONFIGURATION =====
"""
app.config.from_object(Config) charge toute la configuration

À quoi ça sert :
- Lit la classe Config depuis config.py
- Charge les paramètres :
  * OPENAI_API_KEY : clé API (ou non utilisée avec Ollama)
  * LLM_MODEL : modèle à utiliser (gpt-3.5-turbo ou orca-mini)
  * MODEL_NAME : modèle d'embeddings (all-MiniLM-L6-v2)
  * FAISS_INDEX_PATH : chemin vers l'index FAISS
  * PASSAGES_PATH : chemin vers les passages
  * DEBUG : mode debug (True = rechargement auto, affichage erreurs détaillées)
- Ces paramètres sont accessibles via app.config['NOM_PARAM']

Exemple :
  app.config['DEBUG'] = True
  app.config['LLM_MODEL'] = 'orca-mini'
"""
app.config.from_object(Config)

# ===== ENREGISTREMENT DES BLUEPRINTS =====
"""
app.register_blueprint(ask_bp) enregistre la route /api/ask

À quoi ça sert :
- Ajoute tous les endpoints définis dans ask_bp
- ask_bp est un Blueprint qui contient la route POST /api/ask
- Blueprint = groupe de routes réutilisable
- app.register_blueprint(..., url_prefix='/api') serait aussi possible ici
  mais le prefix est déjà défini dans ask.py (url_prefix='/api')

Routes enregistrées après cet appel :
  - POST /api/ask (depuis ask_bp)
  - GET / (défini ci-dessous)
  - GET /health (défini ci-dessous)
"""
app.register_blueprint(ask_bp)


# ===== ROUTE 1 : ENDPOINT ACCUEIL =====
@app.route('/', methods=['GET'])
def home():
    """
    Endpoint : GET /
    
    À quoi ça sert :
    - Retourne des informations sur l'API
    - Point de test pour vérifier que le serveur répond
    - Documente les endpoints disponibles
    
    Requête :
        GET http://localhost:5000/
    
    Réponse (JSON) :
        {
            "message": "RAG Chatbot API",
            "version": "1.0",
            "endpoints": {
                "GET /": "Accueil",
                "GET /health": "Vérifier l'état du serveur",
                "POST /api/ask": "Poser une question au chatbot"
            }
        }
    
    Code HTTP : 200 (OK)
    
    Utilisation :
    - Vérifier que l'API est en ligne
    - Afficher les endpoints disponibles dans le frontend
    - Documentation rapide de l'API
    """
    return jsonify({
        'message': 'RAG Chatbot API',
        'version': '1.0',
        'endpoints': {
            'GET /': 'Accueil',
            'GET /health': 'Vérifier l\'état du serveur',
            'POST /api/ask': 'Poser une question au chatbot'
        }
    })


# ===== ROUTE 2 : ENDPOINT HEALTH CHECK =====
@app.route('/health', methods=['GET'])
def health():
    """
    Endpoint : GET /health
    
    À quoi ça sert :
    - Vérifie que le serveur est en ligne et fonctionnel
    - Utilisé par les clients (frontend, load balancers) pour tester la disponibilité
    - Utile pour les monitoring et alertes
    - Endpoint léger sans charge (pas d'appel à Retriever ni LLMModel)
    
    Requête :
        GET http://localhost:5000/health
    
    Réponse (JSON) :
        {
            "status": "ok",
            "message": "Server is running"
        }
    
    Code HTTP : 200 (OK)
    
    Utilisation :
    - Un frontend peut appeler /health avant d'afficher l'interface
    - Un monitoring peut tester /health toutes les minutes
    - Un load balancer peut utiliser /health pour router les requêtes
    
    Exemple avec curl :
        $ curl http://localhost:5000/health
        {"status":"ok","message":"Server is running"}
    """
    return jsonify({'status': 'ok', 'message': 'Server is running'}), 200


# ===== POINT D'ENTRÉE =====
if __name__ == '__main__':
    """
    À quoi ça sert :
    - '__main__' = condition pour vérifier que ce fichier est exécuté directement
    - Pas déclenché si ce fichier est importé depuis un autre module
    - Permet à app.py d'être soit exécuté, soit importé sans démarrer le serveur
    
    Exemple :
    - python app.py → __name__ == '__main__' → le serveur démarre
    - from app import app → __name__ != '__main__' → le serveur ne démarre pas
    
    Utilité :
    - Permet à d'autres fichiers d'importer 'app' sans le démarrer
    - Exemple : un fichier de test peut faire "from app import app" sans démarrer le serveur
    """
    
    # ===== DÉMARRAGE DU SERVEUR =====
    """
    app.run() démarre le serveur Flask et se met en attente de requêtes HTTP
    
    Paramètres :
    
    debug=app.config['DEBUG']
    ==========================
    - Mode debug activé (DEBUG=True) = rechargement automatique si fichiers modifiés
    - Mode debug activé = affichage détaillé des erreurs en cas de crash
    - Mode debug activé = debugger interactif disponible dans le terminal
    - ATTENTION : Ne JAMAIS utiliser debug=True en production !
    
    Avantages en développement :
      - Si vous modifiez app.py, le serveur redémarre automatiquement
      - Erreurs affichées avec traceback détaillé
      - Debugger Flask disponible
    
    Danger en production :
      - Dépliement plus lent (rechargement constant)
      - Erreurs sensibles exposées aux clients
      - Risque de sécurité
    
    host='0.0.0.0'
    =================
    - Accepte les connexions de n'importe quelle adresse IP
    - 0.0.0.0 = toutes les interfaces réseau disponibles
    - Cela rend le serveur accessible depuis d'autres machines du réseau
    
    Alternatives :
      * '127.0.0.1' ou 'localhost' = accessible seulement depuis cette machine
      * '192.168.1.100' = accessible seulement depuis cette IP spécifique
      * '0.0.0.0' = accessible depuis n'importe où (réseau interne ou internet)
    
    Utilité :
    - host='0.0.0.0' = frontend sur http://192.168.1.5:3000 peut accéder au backend
    - host='127.0.0.1' = seul le localhost peut accéder au backend
    
    port=5000
    ==========
    - Port d'écoute du serveur web
    - 5000 = port classique pour les applications Flask en développement
    - Autres ports courants :
      * 8000 : Django, FastAPI
      * 3000 : Node.js
      * 8080 : Applications web générales
      * 80 : HTTP standard (nécessite admin)
      * 443 : HTTPS standard (nécessite admin)
    
    Accès :
    - http://127.0.0.1:5000 (depuis cette machine)
    - http://localhost:5000 (équivalent au précédent)
    - http://<votre-ip>:5000 (depuis autre machine du réseau)
    
    Exemple de sortie au démarrage :
    ===============================
        * Serving Flask app 'app'
        * Debug mode: on
        * Running on all addresses (0.0.0.0)
        * Running on http://127.0.0.1:5000
        * Running on http://172.26.139.111:5000  (autre interface réseau)
        Press CTRL+C to quit
        * Restarting with stat reloader
        * Debugger is active!
        * Debugger PIN: 116-497-233
    
    À partir de là, le serveur est en attente de requêtes HTTP :
    - Requête GET / → répond avec home()
    - Requête GET /health → répond avec health()
    - Requête POST /api/ask → envoie vers ask_bp (ask.py)
    
    Arrêter le serveur :
    - Appuyez sur CTRL+C dans le terminal
    """
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=5000)