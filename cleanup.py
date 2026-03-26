# cleanup.py - Nettoyer les données de test
import json
import os


def cleanup_data():
    print("🧹 Nettoyage des données...")

    # Nettoyer les rappels
    if os.path.exists("data/reminders.json"):
        with open("data/reminders.json", "r") as f:
            reminders = json.load(f)

        for user_id in reminders:
            cleaned = []
            for r in reminders[user_id]:
                text = r['text']
                # Nettoyer le texte
                while text.startswith('-'):
                    text = text[1:].strip()
                r['text'] = text
                cleaned.append(r)
            reminders[user_id] = cleaned

        with open("data/reminders.json", "w") as f:
            json.dump(reminders, f, indent=4)
        print("✅ Rappels nettoyés")

    # Nettoyer les profils utilisateurs
    if os.path.exists("data/user_data.json"):
        with open("data/user_data.json", "r") as f:
            user_data = json.load(f)

        # Garder seulement les infos utiles
        for user_id in user_data:
            if "name" in user_data[user_id]:
                name = user_data[user_id]["name"]
                # Capitaliser correctement
                user_data[user_id]["name"] = name.capitalize()

        with open("data/user_data.json", "w") as f:
            json.dump(user_data, f, indent=4)
        print("✅ Profils nettoyés")


if __name__ == "__main__":
    cleanup_data()