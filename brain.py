"""
brain.py - Cerveau principal du bot
Coordonne l'analyse, la mémoire et les décisions
"""

from ia import ask_ia
from memory_user import save_name, get_name, save_city, get_city
from reminders import add_reminder, get_reminders, format_reminders, mark_reminder_done
from typing import List, Dict

# ===============================
# 1. LIMITATION DE LA MÉMOIRE
# ===============================
def limit_messages(messages: List[Dict], max_messages: int = 20) -> List[Dict]:
    """
    Limite le nombre de messages pour éviter de dépasser les limites de l'API
    
    Args:
        messages (List): Liste des messages
        max_messages (int): Nombre maximum de messages à conserver
    
    Returns:
        List: Liste des messages limitée
    """
    return messages[-max_messages:]

# ===============================
# 2. RÉSUMÉ AUTOMATIQUE
# ===============================
def summarize_memory(messages: List[Dict]) -> List[Dict]:
    """
    Résume automatiquement l'historique quand il devient trop long
    
    Args:
        messages (List): Historique des messages
    
    Returns:
        List: Historique résumé
    """
    try:
        summary = ask_ia([
            {"role": "system", "content": "Résume cette conversation en gardant les informations importantes (nom, ville, sujets abordés, préférences). Sois concis."},
            *messages
        ])
        
        return [{"role": "system", "content": f"Résumé de la conversation précédente : {summary}"}]
    except:
        # En cas d'erreur, on garde les derniers messages
        return messages[-10:]

# ===============================
# 3. CONTEXTE UTILISATEUR
# ===============================
def build_user_context(user_id: str) -> Dict:
    """
    Construit le contexte utilisateur à partir des données sauvegardées
    
    Args:
        user_id (str): Identifiant de l'utilisateur
    
    Returns:
        Dict: Message système avec le contexte utilisateur
    """
    name = get_name(user_id)
    city = get_city(user_id)
    
    context_parts = ["Informations sur l'utilisateur :"]
    
    if name:
        context_parts.append(f"- Prénom : {name}")
    if city:
        context_parts.append(f"- Ville : {city}")
    
    if len(context_parts) == 1:
        context_parts.append("- Aucune information personnelle enregistrée")
    
    context = "\n".join(context_parts)
    
    return {
        "role": "system",
        "content": context
    }

# ===============================
# 4. CERVEAU PRINCIPAL
# ===============================
def decide(intent: str, user_input: str, history: List[Dict], user_id: str) -> str:
    user_input_lower = user_input.lower()

    # ========== SECTION ANALYSE D'IMAGE ==========
    if "image" in user_input_lower or "photo" in user_input_lower or "analyse" in user_input_lower:
        # Vérifier si un fichier image est référencé
        if "upload" in user_input_lower or "télécharge" in user_input_lower:
            return "📸 Pour analyser une image, tu peux :\n\n1. Uploader un fichier dans l'interface\n2. Me donner une URL d'image\n3. Me décrire ce que tu veux analyser"

        # Détecter le type d'analyse
        if "texte" in user_input_lower or "text" in user_input_lower:
            return "📄 Pour extraire du texte, envoie-moi l'image et je lirai le texte contenu."
        elif "objet" in user_input_lower:
            return "🔍 Envoie-moi l'image et je te listerai les objets que je vois."
        elif "personne" in user_input_lower or "gens" in user_input_lower:
            return "👥 Envoie-moi l'image et je décrirai les personnes présentes."
        elif "couleur" in user_input_lower:
            return "🎨 Envoie-moi l'image et j'analyserai les couleurs dominantes."
        else:
            return "🖼️ Envoie-moi une image et je pourrai :\n- Décrire ce que je vois\n- Extraire le texte\n- Lister les objets\n- Analyser les couleurs\n- Répondre à tes questions sur l'image"

    # ========== SECTION MÉTÉO ==========
    if intent == "weather":
        city = get_city(user_id)

        # Vérifier si la ville est définie
        if not city:
            return "🌤️ Pour te donner la météo, dis-moi d'abord où tu es !\n\nExemples :\n• « Je suis à Paris »\n• « J'habite à Lyon »\n• « Ma ville est Marseille »"

        # Vérifier si on demande les prévisions
        include_forecast = any(
            word in user_input_lower for word in ["prévision", "prevision", "prochain", "jours", "semaine"])

        # Importer la fonction météo
        from weather import get_weather_with_context

        # Récupérer et formater la météo
        weather_info = get_weather_with_context(city, include_forecast)

        return weather_info
    """
    Décide de l'action à entreprendre en fonction de l'intention
    
    Args:
        intent (str): Intention détectée
        user_input (str): Message utilisateur original
        history (List): Historique de la conversation
        user_id (str): Identifiant de l'utilisateur
    
    Returns:
        str: Réponse du bot
    """
    user_input_lower = user_input.lower()
    
    # ========== SECTION 1: RAPPELS ==========
    if intent == "reminder":
        # Marquer un rappel comme fait
        if "fait" in user_input_lower or "terminé" in user_input_lower:
            import re
            numbers = re.findall(r'\d+', user_input)
            if numbers:
                reminder_id = int(numbers[0])
                if mark_reminder_done(user_id, reminder_id):
                    return f"✅ Rappel {reminder_id} marqué comme terminé !"
                return f"❌ Rappel {reminder_id} introuvable"
        
        # Créer un nouveau rappel
        triggers = ["rappelle", "souviens", "note", "pense à", "mémorise", "rappeler"]
        for trigger in triggers:
            if trigger in user_input_lower:
                parts = user_input_lower.split(trigger, 1)
                if len(parts) > 1:
                    reminder_text = parts[1].strip()
                    # Nettoyer les caractères indésirables
                    reminder_text = reminder_text.strip(".,!?;:")
                    # Supprimer les tirets multiples au début
                    while reminder_text.startswith('-') or reminder_text.startswith(' '):
                        reminder_text = reminder_text[1:].strip()
                    # Supprimer les mots vides au début
                    for prefix in ["de", "moi", "de moi", "de me"]:
                        if reminder_text.startswith(prefix):
                            reminder_text = reminder_text[len(prefix):].strip()

                    if reminder_text and len(reminder_text) > 1:
                        reminder = add_reminder(user_id, reminder_text)
                        return f"✅ Je note : « {reminder_text} »\n💡 Pour le marquer comme fait, dis « fait {reminder['id']} »"
        
        # Afficher les rappels
        if any(x in user_input_lower for x in ["mes rappels", "liste", "affiche", "voir"]):
            return format_reminders(user_id)
        
        return "💡 Pour ajouter un rappel : « Rappelle-moi de... »\nPour voir tes rappels : « Mes rappels »"


    # ========== SECTION 2: CAPTURE INFOS UTILISATEUR ==========
    # Détection du nom
    name_triggers = ["je m'appelle", "moi c'est", "mon nom est", "mon prénom est"]
    for trigger in name_triggers:
        if trigger in user_input_lower:
            # Extraire le nom après le trigger
            parts = user_input_lower.split(trigger, 1)
            if len(parts) > 1:
                name_part = parts[1].strip()
                # Prendre le premier mot
                words = name_part.split()
                if words:
                    name = words[0].capitalize()
                    # Nettoyer la ponctuation
                    name = name.strip(".,!?;:")
                    if name:
                        from memory_user import save_name
                        saved_name = save_name(user_id, user_input)
                        if saved_name:
                            return f"Enchanté {saved_name} 👋 Je m'appelle Zola, ravi de te rencontrer !"

    # Détection de la ville
    city_triggers = ["je suis à", "j'habite à", "ma ville est", "je vis à"]
    for trigger in city_triggers:
        if trigger in user_input_lower:
            parts = user_input_lower.split(trigger, 1)
            if len(parts) > 1:
                city_part = parts[1].strip()
                words = city_part.split()
                if words:
                    city = words[0].capitalize()
                    city = city.strip(".,!?;:")
                    if city:
                        from memory_user import save_city
                        saved_city = save_city(user_id, user_input)
                        if saved_city:
                            return f"Super, tu es à {saved_city} 📍 Je note ça dans ma mémoire !"

    # ========== SECTION 3: RÈGLES RAPIDES ==========
    # Demande du nom
    if any(x in user_input_lower for x in ["comment je m'appelle", "quel est mon nom", "mon nom"]):
        name = get_name(user_id)
        if name:
            return f"Tu t'appelles {name} ! C'est bien ça ? 😊"
        return "Je ne connais pas encore ton nom. Dis-moi « Je m'appelle X »"

    # Demande de la ville
    if any(x in user_input_lower for x in ["où je suis", "ma ville", "où j'habite"]):
        city = get_city(user_id)
        if city:
            return f"Tu es à {city} ! 🌍"
        return "Je ne sais pas encore où tu habites. Dis-moi « Je suis à Paris »"

    # ========== SECTION 4: AU REVOIR ==========
    if intent == "goodbye":
        name = get_name(user_id)
        if name:
            return f"À bientôt {name} ! Passe une excellente journée 👋"
        return "À bientôt ! N'hésite pas à revenir me parler 👋"

    # ========== SECTION 5: SALUTATIONS ==========
    if intent == "greeting":
        name = get_name(user_id)
        if name:
            return f"Salut {name} ! Comment vas-tu aujourd'hui ? 😊"
        return "Salut ! Je suis Zola, ton assistant. Comment tu t'appelles ?"

    # ========== SECTION 6: CONSTRUCTION CONTEXTE IA ==========
    
    # Construction des messages pour l'IA
    messages = history.copy() if history else []
    
    # Ajout du message utilisateur
    messages.append({
        "role": "user",
        "content": user_input
    })
    
    # Ajout du contexte utilisateur
    user_context = build_user_context(user_id)
    messages.insert(0, user_context)
    
    # Gestion intelligente de la mémoire
    if len(messages) > 30:
        # Si trop de messages, on résume
        messages = summarize_memory(messages)
    
    # Limitation du nombre de messages
    messages = limit_messages(messages)
    
    # ========== SECTION 7: APPEL IA ==========
    try:
        return ask_ia(messages)
    except Exception as e:
        print(f"Erreur lors de l'appel IA: {e}")
        return "Désolé, j'ai un petit problème technique. Réessaie dans un instant ! 🤖"