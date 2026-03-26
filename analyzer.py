# analyzer.py - Ajouter les mots-clés manquants
def analyze(text: str) -> str:
    text = text.lower()

    # Salutations
    if any(x in text for x in ["salut", "bonjour", "coucou", "hey", "hello"]):
        return "greeting"

    # Prix
    if any(x in text for x in ["prix", "coût", "tarif", "combien", "€", "euro"]):
        return "price"

    # Code
    if any(x in text for x in ["python", "code", "programme", "fonction", "classe"]):
        return "code"

    # Émotions
    if any(x in text for x in ["fatigué", "stressé", "triste", "content", "heureux"]):
        return "emotion"

    # Météo - AJOUT
    if any(x in text for x in ["météo", "temps", "pluie", "soleil", "nuage", "degrés", "température", "il fait"]):
        return "weather"

    # Rappels - AJOUT
    if any(x in text for x in ["rappelle", "souviens", "note", "pense à", "mémorise", "rappeler"]):
        return "reminder"

    # Au revoir - AJOUT
    if any(x in text for x in ["au revoir", "bye", "à plus", "ciao", "adieu", "à bientôt", "salut"]):
        return "goodbye"

    # Questions
    if "?" in text:
        return "question"

    return "default"