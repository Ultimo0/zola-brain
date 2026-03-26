"""
vision.py - Module d'analyse d'image avec Mistral AI
Permet à Zola d'analyser et décrire des images
"""

import os
import base64
import requests
from typing import Optional, Dict, List, Union
from dotenv import load_dotenv
from mistralai.client import Mistral
import tempfile
from PIL import Image
import io
import mimetypes

load_dotenv()

# Configuration
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("❌ API_KEY non trouvée dans le fichier .env")

# Initialisation du client Mistral
client = Mistral(api_key=API_KEY)

# Modèle pour la vision (prend en charge les images)
VISION_MODEL = "pixtral-12b-2409"  # Modèle Mistral avec vision

# Types d'analyse supportés
ANALYSIS_TYPES = {
    "general": "Décris cette image de façon naturelle, comme si tu la racontais. Qu’est-ce qui attire l’œil en premier ? Quels sont les détails importants ? Donne une impression d’ensemble.",
    "objects": "Identifie les objets présents avec précision. Classe-les par catégories (mobilier, outils, végétaux, etc.). Mentionne leur état, leur matière ou leur position si c’est pertinent.",
    "text": "Recopie tout le texte visible dans l’image. Respecte la typographie, la casse et l’emplacement si cela a du sens. S’il n’y a pas de texte, indique-le clairement.",
    "people": "Décris les personnes : âge estimé, style vestimentaire, posture, expression du visage, interaction éventuelle entre elles. Donne une impression sur leur état d’esprit.",
    "scene": "Raconte la scène : où se passe l’action, quelle ambiance s’en dégage, quels éléments contextuels (époque, lieu, lumière) aident à comprendre ce qui se joue. Propose une petite histoire.",
    "colors": "Analyse les couleurs principales avec des noms précis (ex. bleu canard, terre de Sienne). Parle de la température générale (chaude/froide), des contrastes et de la façon dont la lumière est utilisée.",
    "question": "Réponds à une question précise sur l’image en t’appuyant sur ce que tu vois. Sois factuel·le, mais n’hésite pas à interpréter si la question l’exige."
}

def encode_image(image_path: str) -> str:
    """
    Encode une image en base64

    Args:
        image_path (str): Chemin vers l'image

    Returns:
        str: Image encodée en base64
    """
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def encode_image_from_bytes(image_bytes: bytes) -> str:
    """
    Encode des bytes d'image en base64

    Args:
        image_bytes (bytes): Bytes de l'image

    Returns:
        str: Image encodée en base64
    """
    return base64.b64encode(image_bytes).decode("utf-8")

def get_image_mime_type(image_path: str) -> str:
    """
    Détermine le type MIME d'une image

    Args:
        image_path (str): Chemin vers l'image

    Returns:
        str: Type MIME (image/jpeg, image/png, etc.)
    """
    ext = os.path.splitext(image_path)[1].lower()
    mime_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
        ".tiff": "image/tiff",
        ".svg": "image/svg+xml"
    }
    return mime_types.get(ext, "image/jpeg")

def download_image_from_url(url: str) -> Optional[bytes]:
    """
    Télécharge une image depuis une URL

    Args:
        url (str): URL de l'image

    Returns:
        Optional[bytes]: Bytes de l'image ou None en cas d'erreur
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        # Vérifier que c'est bien une image
        content_type = response.headers.get('content-type', '')
        if 'image' not in content_type:
            print(f"⚠️ L'URL ne pointe pas vers une image: {content_type}")
            return None

        return response.content
    except requests.exceptions.Timeout:
        print(f"⏰ Timeout lors du téléchargement: {url}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Erreur lors du téléchargement de l'image: {e}")
        return None

def resize_image_if_needed(image_bytes: bytes, max_size_mb: float = 5.0) -> bytes:
    """
    Redimensionne l'image si elle est trop grande

    Args:
        image_bytes (bytes): Bytes de l'image
        max_size_mb (float): Taille maximale en Mo

    Returns:
        bytes: Bytes de l'image (éventuellement redimensionnée)
    """
    size_mb = len(image_bytes) / (1024 * 1024)

    if size_mb <= max_size_mb:
        return image_bytes

    try:
        # Ouvrir l'image avec PIL
        image = Image.open(io.BytesIO(image_bytes))

        # Calculer le ratio de réduction
        ratio = (max_size_mb / size_mb) ** 0.5
        new_width = int(image.width * ratio)
        new_height = int(image.height * ratio)

        # Redimensionner
        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Sauvegarder en mémoire
        output = io.BytesIO()
        image.save(output, format=image.format or 'JPEG', quality=85)
        return output.getvalue()

    except Exception as e:
        print(f"⚠️ Erreur lors du redimensionnement: {e}")
        return image_bytes

def analyze_image(
    image: Union[str, bytes],
    analysis_type: str = "general",
    custom_question: str = None
) -> str:
    """
    Analyse une image avec Mistral AI

    Args:
        image (Union[str, bytes]): Chemin vers l'image, URL, ou bytes de l'image
        analysis_type (str): Type d'analyse (general, objects, text, people, scene, colors, question)
        custom_question (str): Question personnalisée (pour analysis_type="question")

    Returns:
        str: Description ou analyse de l'image
    """
    try:
        # Étape 1: Récupérer l'image
        image_base64 = None
        mime_type = "image/jpeg"

        if isinstance(image, str):
            if image.startswith(("http://", "https://")):
                # URL
                print(f"📥 Téléchargement depuis URL: {image[:50]}...")
                image_bytes = download_image_from_url(image)
                if not image_bytes:
                    return "❌ Impossible de télécharger l'image depuis l'URL. Vérifie que le lien est valide."
                image_bytes = resize_image_if_needed(image_bytes)
                image_base64 = encode_image_from_bytes(image_bytes)
                mime_type = "image/jpeg"  # Par défaut pour les URLs
            elif os.path.isfile(image):
                # Chemin local
                print(f"📁 Chargement depuis fichier: {image}")
                image_base64 = encode_image(image)
                mime_type = get_image_mime_type(image)
            else:
                return "❌ Image non trouvée. Vérifie le chemin ou l'URL."
        else:
            # Bytes
            image_bytes = resize_image_if_needed(image)
            image_base64 = encode_image_from_bytes(image_bytes)
            mime_type = "image/jpeg"

        # Étape 2: Construire le prompt
        if analysis_type == "question" and custom_question:
            prompt = f"Analyse cette image et réponds à cette question : {custom_question}"
        else:
            prompt = ANALYSIS_TYPES.get(analysis_type, ANALYSIS_TYPES["general"])

        # Étape 3: Construire le message avec l'image
        messages = [
            {
                "role": "system",
                "content": (
                    "Tu es Zola, un assistant IA capable d'analyser des images. "
                    "Tu es précis, détaillé et tu décris ce que tu vois de manière claire et structurée. "
                    "Tu utilises un langage naturel et accessible. "
                    "Si tu ne vois pas quelque chose, tu le dis honnêtement."
                )
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": f"data:{mime_type};base64,{image_base64}"
                    }
                ]
            }
        ]

        # Étape 4: Appel à l'API
        print(f"🔍 Analyse en cours avec {VISION_MODEL}...")
        response = client.chat.complete(
            model=VISION_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        result = response.choices[0].message.content

        # Vérifier que la réponse n'est pas vide
        if not result or result.strip() == "":
            return "🤔 Je n'arrive pas à analyser cette image. Peux-tu essayer avec une autre image ?"

        return result

    except Exception as e:
        error_msg = str(e)
        print(f"❌ Erreur lors de l'analyse d'image: {error_msg}")

        # Messages d'erreur plus conviviaux
        if "401" in error_msg or "403" in error_msg:
            return "🔑 Erreur d'authentification. Vérifie ta clé API Mistral."
        elif "429" in error_msg:
            return "⏳ Trop de requêtes. Attends un peu avant de réessayer."
        elif "timeout" in error_msg.lower():
            return "⏰ Le serveur met trop de temps à répondre. Réessaie dans un instant."
        elif "model" in error_msg.lower():
            return f"🤖 Le modèle {VISION_MODEL} n'est pas disponible. Vérifie que tu utilises le bon modèle."
        else:
            return f"❌ Désolé, je n'ai pas pu analyser cette image. Erreur: {error_msg[:100]}"

def extract_text_from_image(image: Union[str, bytes]) -> str:
    """
    Extrait le texte d'une image (OCR)

    Args:
        image (Union[str, bytes]): Chemin vers l'image ou bytes

    Returns:
        str: Texte extrait
    """
    return analyze_image(image, analysis_type="text")

def detect_objects(image: Union[str, bytes]) -> str:
    """
    Détecte les objets dans une image

    Args:
        image (Union[str, bytes]): Chemin vers l'image ou bytes

    Returns:
        str: Liste des objets détectés
    """
    return analyze_image(image, analysis_type="objects")

def analyze_people(image: Union[str, bytes]) -> str:
    """
    Analyse les personnes dans une image

    Args:
        image (Union[str, bytes]): Chemin vers l'image ou bytes

    Returns:
        str: Description des personnes
    """
    return analyze_image(image, analysis_type="people")

def analyze_colors(image: Union[str, bytes]) -> str:
    """
    Analyse les couleurs d'une image

    Args:
        image (Union[str, bytes]): Chemin vers l'image ou bytes

    Returns:
        str: Analyse des couleurs
    """
    return analyze_image(image, analysis_type="colors")

def analyze_scene(image: Union[str, bytes]) -> str:
    """
    Analyse la scène d'une image

    Args:
        image (Union[str, bytes]): Chemin vers l'image ou bytes

    Returns:
        str: Description de la scène
    """
    return analyze_image(image, analysis_type="scene")

def ask_question_about_image(image: Union[str, bytes], question: str) -> str:
    """
    Pose une question spécifique sur une image

    Args:
        image (Union[str, bytes]): Chemin vers l'image ou bytes
        question (str): Question à poser

    Returns:
        str: Réponse à la question
    """
    return analyze_image(image, analysis_type="question", custom_question=question)

def analyze_multiple_images(images: List[Union[str, bytes]]) -> str:
    """
    Analyse plusieurs images simultanément

    Args:
        images (List): Liste d'images (chemins, URLs ou bytes)

    Returns:
        str: Analyse comparative des images
    """
    if not images:
        return "❌ Aucune image fournie."

    try:
        content = [{
            "type": "text",
            "text": "Compare et analyse ces images ensemble. Décris leurs similitudes et différences. Sois détaillé."
        }]

        for i, img in enumerate(images):
            # Récupérer l'image
            if isinstance(img, str):
                if img.startswith(("http://", "https://")):
                    image_bytes = download_image_from_url(img)
                    if not image_bytes:
                        continue
                    img_base64 = encode_image_from_bytes(image_bytes)
                elif os.path.isfile(img):
                    img_base64 = encode_image(img)
                else:
                    continue
            else:
                img_base64 = encode_image_from_bytes(img)

            content.append({
                "type": "image_url",
                "image_url": f"data:image/jpeg;base64,{img_base64}"
            })

        if len(content) == 1:
            return "❌ Impossible de charger les images."

        messages = [
            {
                "role": "system",
                "content": "Tu es Zola, un assistant IA expert en analyse d'images comparatives."
            },
            {
                "role": "user",
                "content": content
            }
        ]

        response = client.chat.complete(
            model=VISION_MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=800
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"❌ Erreur lors de l'analyse multiple: {str(e)}"

# ===============================
# FONCTION DE TEST
# ===============================

def test_vision():
    """
    Fonction de test pour le module vision
    """
    print("\n" + "="*50)
    print("🖼️ TEST DU MODULE D'ANALYSE D'IMAGE")
    print("="*50)

    # URL d'une image de test
    test_image = "https://images.unsplash.com/photo-1506905925346-21bda4d32df4"

    print("\n📸 Image de test: Paysage de montagne")
    print("-"*40)

    # Test 1: Description générale
    print("\n🔍 Test 1: Description générale")
    result = analyze_image(test_image, "general")
    print(result[:200] + "..." if len(result) > 200 else result)

    # Test 2: Détection d'objets
    print("\n\n🔍 Test 2: Détection d'objets")
    result = analyze_image(test_image, "objects")
    print(result[:200] + "..." if len(result) > 200 else result)

    # Test 3: Analyse des couleurs
    print("\n\n🎨 Test 3: Analyse des couleurs")
    result = analyze_image(test_image, "colors")
    print(result[:200] + "..." if len(result) > 200 else result)

    print("\n\n✅ Test terminé")

if __name__ == "__main__":
    test_vision()