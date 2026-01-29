"""
Module index_data.py

Rôle : Indexation des documents
Utilité : Traite les PDF/CSV, extrait le texte, le découpe en passages,
          génère les embeddings et crée l'index FAISS pour la recherche vectorielle

Workflow :
  1. Charge tous les PDF et CSV depuis data/raw/
  2. Extrait le texte avec pdf_to_text.py
  3. Nettoie et découpe en passages avec preprocess.py
  4. Convertit chaque passage en vecteur avec SentenceTransformer
  5. Stocke les vecteurs dans FAISS
  6. Sauvegarde les passages originaux en pickle
"""

import os
import pickle
from pathlib import Path
from typing import List, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

from config import Config
from utils.pdf_to_text import extract_pdf_text
from utils.preprocess import preprocess_and_chunk


def load_documents() -> List[Tuple[str, str]]:
    """
    Charge tous les documents (PDF et CSV) depuis le dossier data/raw/
    
    Returns:
        List[Tuple[str, str]]: Liste de tuples (nom_fichier, texte_extrait)
    """
    documents = []
    raw_data_path = Path(Config.DATA_RAW_PATH)
    
    if not raw_data_path.exists():
        print(f"⚠️ Dossier {raw_data_path} n'existe pas")
        return documents
    
    print(f"📂 Chargement des documents depuis {raw_data_path}...")
    
    # Traiter les PDF
    for pdf_file in raw_data_path.glob("*.pdf"):
        print(f"  📄 PDF: {pdf_file.name}")
        try:
            text = extract_pdf_text(str(pdf_file))
            documents.append((pdf_file.name, text))
            print(f"    ✓ Extrait avec succès")
        except Exception as e:
            print(f"    ❌ Erreur : {e}")
    
    # Traiter les CSV
    for csv_file in raw_data_path.glob("*.csv"):
        print(f"  📊 CSV: {csv_file.name}")
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                text = f.read()
            documents.append((csv_file.name, text))
            print(f"    ✓ Chargé avec succès")
        except Exception as e:
            print(f"    ❌ Erreur : {e}")
    
    return documents


def create_index(passages: List[str]) -> Tuple[faiss.IndexFlatL2, np.ndarray]:
    """
    Crée un index FAISS à partir des passages
    
    Args:
        passages (List[str]): Liste des passages à indexer
    
    Returns:
        Tuple[faiss.IndexFlatL2, np.ndarray]: (index FAISS, embeddings)
    """
    print(f"\n🔄 Génération des embeddings pour {len(passages)} passages...")
    
    # Charger le modèle d'embeddings
    model = SentenceTransformer(Config.EMBEDDING_MODEL)
    
    # Générer les embeddings
    embeddings = model.encode(passages, show_progress_bar=True, convert_to_numpy=True)
    
    # Créer l'index FAISS
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings.astype(np.float32))
    
    print(f"✓ Index créé avec {len(passages)} passages ({dimension} dimensions)")
    
    return index, embeddings


def index_all_documents():
    """
    Indexe tous les documents et sauvegarde l'index
    """
    print("🚀 Démarrage de l'indexation...\n")
    
    # 1. Charger les documents
    documents = load_documents()
    if not documents:
        print("❌ Aucun document trouvé à indexer")
        return
    
    # 2. Extraire et nettoyer le texte
    print(f"\n✂️ Découpage des documents en passages...")
    all_passages = []
    for doc_name, text in documents:
        passages = preprocess_and_chunk(text)
        all_passages.extend(passages)
        print(f"  {doc_name}: {len(passages)} passages")
    
    print(f"  Total: {len(all_passages)} passages")
    
    # 3. Créer l'index FAISS
    index, embeddings = create_index(all_passages)
    
    # 4. Sauvegarder les fichiers
    vector_db_path = Path(Config.VECTOR_DB_PATH)
    vector_db_path.mkdir(parents=True, exist_ok=True)
    
    # Sauvegarder l'index FAISS
    index_path = vector_db_path / "faiss.index"
    faiss.write_index(index, str(index_path))
    print(f"💾 Index FAISS sauvegardé: {index_path}")
    
    # Sauvegarder les passages
    passages_path = vector_db_path / "passages.pkl"
    with open(passages_path, 'wb') as f:
        pickle.dump(all_passages, f)
    print(f"💾 Passages sauvegardés: {passages_path}")
    
    print(f"\n✅ Indexation terminée!")
    print(f"   - {len(all_passages)} passages indexés")
    print(f"   - Fichiers sauvegardés dans {vector_db_path}")


if __name__ == "__main__":
    index_all_documents()
