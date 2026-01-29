"""
Module pdf_to_text.py

Rôle : Extraire le texte des fichiers PDF
Utilité : Convertit les documents PDF en texte brut pour les traiter dans le pipeline RAG
"""

import fitz
import os
import PyPDF2


def extract_pdf_text(pdf_path):
    """
    Extrait le texte intégral d'un fichier PDF avec PyMuPDF (fitz).
    
    Paramètres :
        pdf_path (str) : Chemin complet du fichier PDF
    
    Retour :
        str : Tout le texte du PDF
    """
    text = ""
    try:
        doc = fitz.open(pdf_path)
        
        for page in doc:
            text += page.get_text()
        
        doc.close()
        
    except AttributeError:
        # Ancienne version de PyMuPDF
        doc = fitz.open(pdf_path)
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            text += page.get_text()
        
        doc.close()
    
    return text


def extract_text_from_pdf(pdf_path):
    """
    Approche alternative : Extrait le texte d'un PDF avec PyPDF2.
    
    Paramètres :
        pdf_path (str) : Chemin du fichier PDF
    
    Retour :
        str : Texte extrait du PDF
    """
    text = ""
    
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        
        for page in reader.pages:
            text += page.extract_text()
    
    return text


def process_pdf_directory(directory):
    """
    Traite TOUS les fichiers PDF d'un répertoire.
    
    Paramètres :
        directory (str) : Chemin du répertoire contenant les PDFs
    
    Retour :
        dict : Dictionnaire {nom_fichier: texte_extrait}
    """
    all_texts = {}
    
    for filename in os.listdir(directory):
        
        if filename.endswith('.pdf'):
            
            pdf_path = os.path.join(directory, filename)
            
            all_texts[filename] = extract_text_from_pdf(pdf_path)
    
    return all_texts