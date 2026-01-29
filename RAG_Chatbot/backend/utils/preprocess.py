"""
Module preprocess.py

Rôle : Nettoyer et découper le texte en passages
Utilité : Prépare le texte brut (venant des PDFs/CSVs) pour l'indexation
          Transforme le texte en passages courts et uniformes pour FAISS
"""

import re
import string


def clean_text(text):
    """
    Nettoie et normalise le texte pour préparation à l'indexation.
    """
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    text = text.translate(str.maketrans('', '', string.punctuation))
    return text.strip()


def chunk_text(text, chunk_size=512, overlap=50):
    """
    Découpe le texte en passages courts avec chevauchement.
    
    Paramètres :
        text (str) : Texte à découper
        chunk_size (int) : Nombre de mots par passage (défaut 512)
        overlap (int) : Chevauchement en mots entre passages (défaut 50)
    
    Retour :
        list : Liste de passages
    """
    words = text.split()
    
    if len(words) <= chunk_size:
        return [text]
    
    passages = []
    for i in range(0, len(words), chunk_size - overlap):
        passage = " ".join(words[i : i + chunk_size])
        passages.append(passage)
    
    return passages


def preprocess_and_chunk(text, chunk_size=512, overlap=50):
    """
    Combine nettoyage et découpage du texte en une seule fonction.
    
    Paramètres :
        text (str) : Texte brut à traiter
        chunk_size (int) : Nombre de mots par passage
        overlap (int) : Chevauchement en mots
    
    Retour :
        list : Liste de passages nettoyés et découpés
    """
    clean = clean_text(text)
    chunks = chunk_text(clean, chunk_size=chunk_size, overlap=overlap)
    return chunks
