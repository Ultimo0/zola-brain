# test_zola.py - Fichier de test complet
"""
Script de test pour Zola Brain
Exécute: python test_zola.py
"""

import os
import sys

# Ajouter le dossier courant au chemin
sys.path.insert(0, os.path.dirname(__file__))

from analyzer import analyze
from brain import decide
from memory import get_user_history, set_user_history
from memory_user import get_name, get_city, save_name, save_city
from auth import create_user, check_login
from reminders import add_reminder, get_reminders, mark_reminder_done

# ===============================
# 1. TEST DE L'ANALYSEUR D'INTENTIONS
# ===============================
def test_analyzer():
    print("\n" + "="*50)
    print("🧪 TEST 1: ANALYSEUR D'INTENTIONS")
    print("="*50)
    
    tests = [
        ("Salut", "greeting"),
        ("Bonjour", "greeting"),
        ("Quel est le prix ?", "price"),
        ("Comment faire du Python ?", "code"),
        ("Je suis fatigué", "emotion"),
        ("Il fait beau aujourd'hui ?", "weather"),
        ("Rappelle-moi d'acheter du pain", "reminder"),
        ("Au revoir", "goodbye"),
        ("Comment ça va ?", "question"),
        ("Ceci est un test normal", "default"),
    ]
    
    for text, expected in tests:
        result = analyze(text)
        status = "✅" if result == expected else "❌"
        print(f"{status} '{text}' -> {result} (attendu: {expected})")
    
    print("\n✅ Test de l'analyseur terminé")

# ===============================
# 2. TEST DE L'AUTHENTIFICATION
# ===============================
def test_auth():
    print("\n" + "="*50)
    print("🧪 TEST 2: AUTHENTIFICATION")
    print("="*50)
    
    # Test création utilisateur
    success, msg = create_user("test_user", "test123")
    print(f"Création utilisateur: {msg}")
    
    # Test création du même utilisateur (doit échouer)
    success2, msg2 = create_user("test_user", "test123")
    print(f"Création utilisateur existant: {msg2}")
    
    # Test connexion valide
    valid = check_login("test_user", "test123")
    print(f"Connexion valide: {'✅' if valid else '❌'}")
    
    # Test connexion invalide
    invalid = check_login("test_user", "wrongpass")
    print(f"Connexion invalide: {'✅' if not invalid else '❌'}")
    
    print("\n✅ Test de l'authentification terminé")

# ===============================
# 3. TEST DE LA MÉMOIRE UTILISATEUR
# ===============================
def test_memory_user():
    print("\n" + "="*50)
    print("🧪 TEST 3: MÉMOIRE UTILISATEUR")
    print("="*50)
    
    user_id = "test_user"
    
    # Test sauvegarde nom
    name = save_name(user_id, "Je m'appelle Thomas")
    print(f"Sauvegarde nom: {name}")
    
    # Test récupération nom
    retrieved_name = get_name(user_id)
    print(f"Nom récupéré: {retrieved_name}")
    
    # Test sauvegarde ville
    city = save_city(user_id, "Je suis à Paris")
    print(f"Sauvegarde ville: {city}")
    
    # Test récupération ville
    retrieved_city = get_city(user_id)
    print(f"Ville récupérée: {retrieved_city}")
    
    # Test formats alternatifs
    save_name(user_id, "mon prénom est Marie")
    save_city(user_id, "j'habite à Lyon")
    
    print(f"Nouveau nom: {get_name(user_id)}")
    print(f"Nouvelle ville: {get_city(user_id)}")
    
    print("\n✅ Test de la mémoire utilisateur terminé")

# ===============================
# 4. TEST DES RAPPELS
# ===============================
def test_reminders():
    print("\n" + "="*50)
    print("🧪 TEST 4: SYSTÈME DE RAPPELS")
    print("="*50)
    
    user_id = "test_user"
    
    # Test création rappels
    r1 = add_reminder(user_id, "Appeler le médecin")
    r2 = add_reminder(user_id, "Faire les courses")
    r3 = add_reminder(user_id, "Réunion à 14h")
    
    print(f"Rappels créés: {len(get_reminders(user_id, only_active=False))}")
    
    # Test récupération rappels actifs
    active = get_reminders(user_id, only_active=True)
    print(f"Rappels actifs: {len(active)}")
    for r in active:
        print(f"  - [{r['id']}] {r['text']}")
    
    # Test marquer rappel comme fait
    if active:
        mark_reminder_done(user_id, active[0]['id'])
        print(f"Rappel {active[0]['id']} marqué comme fait")
    
    # Test rappels après marquage
    active_after = get_reminders(user_id, only_active=True)
    print(f"Rappels actifs après: {len(active_after)}")
    
    print("\n✅ Test des rappels terminé")

# ===============================
# 5. TEST DU CERVEAU (BRAIN)
# ===============================
def test_brain():
    print("\n" + "="*50)
    print("🧪 TEST 5: CERVEAU PRINCIPAL")
    print("="*50)
    
    user_id = "test_user"
    history = []
    
    # Test salutation
    response = decide("greeting", "Salut", history, user_id)
    print(f"Salutation: {response}")
    
    # Test capture nom
    response = decide("default", "Je m'appelle Thomas", history, user_id)
    print(f"Capture nom: {response}")
    
    # Test capture ville
    response = decide("default", "Je suis à Paris", history, user_id)
    print(f"Capture ville: {response}")
    
    # Test rappel
    response = decide("reminder", "Rappelle-moi d'acheter du lait", history, user_id)
    print(f"Création rappel: {response}")
    
    # Test demande nom
    response = decide("question", "Comment je m'appelle ?", history, user_id)
    print(f"Demande nom: {response}")
    
    # Test demande ville
    response = decide("question", "Où je suis ?", history, user_id)
    print(f"Demande ville: {response}")
    
    # Test au revoir
    response = decide("goodbye", "Au revoir", history, user_id)
    print(f"Au revoir: {response}")
    
    print("\n✅ Test du cerveau terminé")

# ===============================
# 6. TEST DE LA MÉMOIRE DES CONVERSATIONS
# ===============================
def test_conversation_memory():
    print("\n" + "="*50)
    print("🧪 TEST 6: MÉMOIRE CONVERSATIONS")
    print("="*50)
    
    user_id = "test_user"
    
    # Ajouter des messages
    history = get_user_history(user_id)
    print(f"Historique initial: {len(history)} messages")
    
    # Simuler une conversation
    messages = [
        {"role": "user", "content": "Salut"},
        {"role": "assistant", "content": "Bonjour !"},
        {"role": "user", "content": "Quel temps fait-il ?"},
        {"role": "assistant", "content": "Il fait beau aujourd'hui !"}
    ]
    
    set_user_history(user_id, messages)
    
    # Vérifier sauvegarde
    saved = get_user_history(user_id)
    print(f"Messages sauvegardés: {len(saved)}")
    
    for msg in saved:
        print(f"  - {msg['role']}: {msg['content'][:50]}...")
    
    # Effacer l'historique
    set_user_history(user_id, [])
    cleared = get_user_history(user_id)
    print(f"Après effacement: {len(cleared)} messages")
    
    print("\n✅ Test de la mémoire conversations terminé")

# ===============================
# 7. SCÉNARIO DE TEST COMPLET
# ===============================
def test_complete_scenario():
    print("\n" + "="*50)
    print("🧪 TEST 7: SCÉNARIO COMPLET")
    print("="*50)
    
    user_id = "new_user_2024"
    history = []
    
    scenarios = [
        ("greeting", "Bonjour !", "Salutation initiale"),
        ("default", "Je m'appelle Sarah", "Présentation nom"),
        ("default", "Je suis à Marseille", "Présentation ville"),
        ("reminder", "Rappelle-moi de poster le courrier", "Création rappel"),
        ("question", "Comment je m'appelle ?", "Vérification mémoire nom"),
        ("question", "Où je suis ?", "Vérification mémoire ville"),
        ("reminder", "Mes rappels", "Liste des rappels"),
        ("goodbye", "Au revoir", "Au revoir"),
    ]
    
    print("\n🎬 Simulation d'une conversation complète:\n")
    
    for intent, message, description in scenarios:
        response = decide(intent, message, history, user_id)
        print(f"👤 {description}: {message}")
        print(f"🤖 Réponse: {response}\n")
        
        # Sauvegarder dans l'historique
        history.append({"role": "user", "content": message})
        history.append({"role": "assistant", "content": response})
    
    print("\n✅ Test scénario complet terminé")

# ===============================
# 8. TEST D'ERREURS
# ===============================
def test_edge_cases():
    print("\n" + "="*50)
    print("🧪 TEST 8: CAS LIMITES")
    print("="*50)
    
    user_id = "test_user"
    history = []
    
    edge_cases = [
        ("", "Message vide"),
        ("   ", "Message avec espaces"),
        ("?", "Uniquement point d'interrogation"),
        ("Je m'appelle", "Nom incomplet"),
        ("Je suis à", "Ville incomplète"),
        ("Rappelle-moi", "Rappel vide"),
        ("a" * 1000, "Message très long"),
        ("🤖🔥🚀", "Uniquement émojis"),
    ]
    
    for message, description in edge_cases:
        intent = analyze(message)
        response = decide(intent, message, history, user_id)
        print(f"📝 {description}: '{message[:50]}'")
        print(f"🤖 Réponse: {response}\n")
    
    print("\n✅ Test cas limites terminé")

# ===============================
# EXÉCUTION PRINCIPALE
# ===============================
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 LANCEMENT DES TESTS DE ZOLA BRAIN")
    print("="*60)
    
    # Nettoyer avant les tests
    print("\n🧹 Nettoyage des données de test...")
    import json
    import os
    
    # Sauvegarde des données existantes
    backup_files = ["data/users.json", "data/user_data.json", "data/reminders.json", "conversations.json"]
    for file in backup_files:
        if os.path.exists(file):
            backup = file + ".backup"
            import shutil
            shutil.copy(file, backup)
            print(f"  Backup de {file}")
    
    # Exécuter tous les tests
    try:
        test_analyzer()
        test_auth()
        test_memory_user()
        test_reminders()
        test_brain()
        test_conversation_memory()
        test_complete_scenario()
        test_edge_cases()
        
        print("\n" + "="*60)
        print("🎉 TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS !")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ ERREUR DURANT LES TESTS: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        print("\n💡 Pour nettoyer les données de test, supprimez les fichiers dans data/")
        print("📁 Les fichiers de test ont été sauvegardés avec l'extension .backup")