"""
ia.py - Interface avec l'API Mistral AI
Gère les appels à l'IA et la génération des réponses
"""

from mistralai.client import Mistral
from dotenv import load_dotenv
import os
from typing import List, Dict

# Chargement des variables d'environnement
load_dotenv()

# Configuration de l'API Mistral
api_key = os.getenv("API_KEY")
if not api_key:
    raise ValueError("❌ API_KEY non trouvée dans le fichier .env")

# Initialisation du client Mistral
client = Mistral(api_key=api_key)

# Configuration du modèle
MODEL = "mistral-small-latest"  # Modèle utilisé

def clean_messages(messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Nettoie les messages pour s'assurer qu'ils sont valides pour l'API
    
    Args:
        messages (List): Liste des messages
    
    Returns:
        List: Liste des messages nettoyés
    """
    cleaned = []
    
    for msg in messages:
        # Vérifier que le message a le bon format
        if not isinstance(msg, dict):
            continue
            
        role = msg.get("role")
        content = msg.get("content")
        
        # Ignorer les messages sans rôle
        if not role:
            continue
            
        # Pour les messages assistant, s'assurer qu'ils ont un contenu
        if role == "assistant":
            if content is None or content == "":
                # Si le message assistant est vide, on le remplace par un message par défaut
                content = "Je réfléchis..."
            cleaned.append({"role": role, "content": content})
        
        # Pour les autres rôles, s'assurer qu'ils ont un contenu non vide
        elif role in ["user", "system"]:
            if content is None or content == "":
                continue  # On ignore les messages vides
            cleaned.append({"role": role, "content": content})
    
    return cleaned

def ask_ia(messages: List[Dict[str, str]]) -> str:
    """
    Envoie une requête à l'API Mistral et retourne la réponse
    
    Args:
        messages (List[Dict]): Liste des messages de la conversation
    
    Returns:
        str: Réponse générée par l'IA
    """
    
    # ========== PERSONNALITÉ DU BOT ==========
    system_prompt = {
        "role": "system",
        "content": (
            "Tu es Zola, un assistant IA intelligent, chaleureux et utile. "
            "Tu parles comme un humain, avec un ton naturel et amical. "
            "Tu es concis mais pas trop, tu vas à l'essentiel tout en restant sympathique. "
            "Tu t'adaptes au contexte de la conversation et aux informations que tu connais sur l'utilisateur. "
            "Si l'utilisateur te donne son nom ou sa ville, tu t'en souviens. "
            "Tu peux aider sur de nombreux sujets : programmation, conseils, informations générales, etc. "
            "Tu réponds en français sauf si l'utilisateur utilise une autre langue."
        )
    }
    
    # Nettoyer les messages avant envoi
    cleaned_messages = clean_messages(messages)
    
    # Construction complète des messages
    full_messages = [system_prompt] + cleaned_messages
    
    # Vérifier qu'il y a au moins un message à envoyer
    if len(full_messages) == 1:  # Seulement le système
        return "Bonjour ! Comment puis-je t'aider aujourd'hui ?"
    
    try:
        # Appel à l'API Mistral
        response = client.chat.complete(
            model=MODEL,
            messages=full_messages,
            temperature=0.7,  # Créativité (0 = strict, 1 = créatif)
            max_tokens=500,   # Longueur maximale de la réponse
            top_p=0.9,        # Diversité des mots
        )
        
        # Extraction de la réponse
        result = response.choices[0].message.content
        
        # Vérifier que la réponse n'est pas vide
        if not result or result.strip() == "":
            return "Désolé, je n'ai pas pu générer une réponse. Peux-tu reformuler ta question ?"
        
        return result
        
    except Exception as e:
        # Gestion des erreurs API
        error_msg = str(e)
        print(f"⚠️ Erreur API Mistral: {error_msg}")
        
        # Messages d'erreur plus conviviaux selon le type d'erreur
        if "400" in error_msg:
            return "Désolé, je n'ai pas bien compris ta demande. Peux-tu reformuler s'il te plaît ? 🙏"
        elif "401" in error_msg or "403" in error_msg:
            return "Je rencontre un problème d'authentification. Vérifie ma configuration API. 🔧"
        elif "429" in error_msg:
            return "Trop de demandes ! Attends un peu avant de me reparler. ⏳"
        else:
            return "Désolé, j'ai un petit problème technique. Réessaie dans un instant ! 🤖"