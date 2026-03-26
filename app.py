"""
app.py - Interface utilisateur avec design moderne
Version 3.0 - Format correct pour Gradio 6.0
"""

import gradio as gr
from analyzer import analyze
from brain import decide
from memory import get_user_history, set_user_history
from auth import create_user, check_login
from memory_user import get_name, get_city
from weather import get_weather_with_context, is_weather_configured
from vision import analyze_image
import random
import os


# ===============================
# FONCTIONS DE L'INTERFACE
# ===============================

def login_register(username: str, password: str, action: str):
    """
    Gère la connexion et l'inscription
    """
    if not username or not password:
        return None, "⚠️ Veuillez remplir tous les champs"

    if action == "Login":
        if check_login(username, password):
            return username, f"✅ Connecté avec succès ! Bienvenue {username} 👋"
        else:
            return None, "❌ Identifiants incorrects"

    elif action == "Créer":
        success, msg = create_user(username, password)
        if success:
            return username, f"✅ {msg} ! Connecte-toi maintenant"
        else:
            return None, f"❌ {msg}"


def get_greeting(username_state):
    """
    Retourne un message de bienvenue personnalisé
    """
    if username_state:
        name = get_name(username_state)
        if name:
            greetings = [
                f"🌟 Salut {name} ! Comment puis-je t'aider aujourd'hui ?",
                f"👋 Bonjour {name} ! Ravi de te revoir !",
                f"💫 Heureux de te voir {name} ! Quoi de neuf ?",
                f"🤗 {name} ! Prêt pour une nouvelle conversation ?"
            ]
        else:
            greetings = [
                f"🌟 Salut {username_state} ! Comment puis-je t'aider aujourd'hui ?",
                f"👋 Bonjour {username_state} ! Ravi de te revoir !"
            ]
        return random.choice(greetings)
    return "👋 Connecte-toi pour commencer à discuter avec Zola !"


def chat(message: str, username_state: str):
    """
    Gère la conversation avec l'utilisateur
    """
    if not username_state:
        return "⚠️ Connecte-toi d'abord pour discuter avec moi !"

    if not message or message.strip() == "":
        return "💬 Tu peux m'écrire quelque chose !"

    user_id = username_state
    user_history = get_user_history(user_id)

    intent = analyze(message)
    response = decide(intent, message, user_history, user_id)

    user_history.append({"role": "user", "content": message})
    user_history.append({"role": "assistant", "content": response})
    set_user_history(user_id, user_history)

    return response


def chat_with_image(message: str, image, history, username_state):
    if not username_state:
        return "", history, "⚠️ Connecte-toi d'abord pour discuter avec moi !"

    if history is None:
        history = []

    if image is not None:
        try:
            msg_lower = message.lower() if message else ""

            if "texte" in msg_lower or "text" in msg_lower:
                analysis = analyze_image(image, analysis_type="text")
            elif "objet" in msg_lower:
                analysis = analyze_image(image, analysis_type="objects")
            elif "personne" in msg_lower or "gens" in msg_lower:
                analysis = analyze_image(image, analysis_type="people")
            elif "couleur" in msg_lower:
                analysis = analyze_image(image, analysis_type="colors")
            elif message and "?" in message:
                analysis = analyze_image(image, analysis_type="question", custom_question=message)
            else:
                analysis = analyze_image(image, analysis_type="general")

            # LIGNE CORRIGÉE
            user_content = f"🖼️ Image: {message if message else 'Analyse d\\ ', image}"
            history.append({"role": "user", "content": user_content})
            history.append({"role": "assistant", "content": analysis})

            return "", history, analysis
        except Exception as e:
            error_msg = f"❌ Erreur: {str(e)}"
            history.append({"role": "assistant", "content": error_msg})
            return "", history, error_msg

    if not message or not message.strip():
        return "", history, "💬 Écris un message ou upload une image !"

    user_id = username_state
    user_history = get_user_history(user_id)
    intent = analyze(message)
    response = decide(intent, message, user_history, user_id)

    user_history.append({"role": "user", "content": message})
    user_history.append({"role": "assistant", "content": response})
    set_user_history(user_id, user_history)

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": response})

    return "", history, response


def clear_chat_history(username_state):
    """
    Efface l'historique de chat
    """
    if username_state:
        set_user_history(username_state, [])
        return "🗑️ Historique effacé !", []
    return "⚠️ Connecte-toi d'abord", []


def show_status(username_state):
    """
    Affiche le statut de l'utilisateur
    """
    if username_state:
        history = get_user_history(username_state)
        msg_count = len(history) // 2
        name = get_name(username_state) or "Non défini"
        city = get_city(username_state) or "Non définie"

        return f"""
        📊 **Statut de {username_state}**

        👤 **Nom** : {name}
        📍 **Ville** : {city}
        💬 **Messages échangés** : {msg_count}
        🧠 **Session active** : Oui
        """
    return "⚠️ Non connecté"


def get_weather_info(username_state):
    """
    Récupère les informations météo
    """
    if not username_state:
        return "⚠️ Connecte-toi d'abord pour voir la météo !"

    city = get_city(username_state)
    if not city:
        return "📍 Pour voir la météo, indique-moi d'abord ta ville.\n\nExemple: « Je suis à Paris »"

    if not is_weather_configured():
        return "🌤️ API météo non configurée. Ajoute WEATHER_API_KEY dans le fichier .env"

    return get_weather_with_context(city, include_forecast=True)


# ===============================
# DESIGN CSS
# ===============================
custom_css = """
/* Style global */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    min-height: 100vh;
}

.gradio-container {
    max-width: 1200px !important;
    margin: 0 auto !important;
    padding: 20px !important;
}

/* En-tête */
.custom-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 30px;
    text-align: center;
    border-radius: 20px;
    margin-bottom: 20px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.custom-header h1 {
    font-size: 2.5em;
    font-weight: 700;
    color: white;
    margin-bottom: 10px;
}

.custom-header p {
    color: rgba(255, 255, 255, 0.9);
    font-size: 1.1em;
}

/* Badges */
.badge-container {
    margin-top: 20px;
    display: flex;
    justify-content: center;
    gap: 10px;
    flex-wrap: wrap;
}

.badge {
    display: inline-block;
    padding: 6px 14px;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 20px;
    font-size: 12px;
    color: white;
    backdrop-filter: blur(10px);
}

/* Section login */
.login-section {
    background: white;
    border-radius: 20px;
    padding: 25px;
    margin-bottom: 20px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

/* Champs de texte */
input, textarea {
    border: 2px solid #e0e0e0 !important;
    border-radius: 12px !important;
    padding: 12px 16px !important;
    font-size: 14px !important;
    transition: all 0.3s ease !important;
}

input:focus, textarea:focus {
    border-color: #667eea !important;
    outline: none !important;
}

/* Boutons */
button, .gr-button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    color: white !important;
    transition: all 0.3s ease !important;
    cursor: pointer !important;
}

button:hover, .gr-button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4) !important;
}

/* Boutons d'action */
.action-btn {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #4f46e5 !important;
    border: 1px solid #e0e0e0 !important;
}

.action-btn:hover {
    background: white !important;
    transform: translateY(-2px) !important;
}

/* Chatbot */
.gradio-chatbot {
    border-radius: 20px !important;
    background: white !important;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1) !important;
    overflow: hidden !important;
    margin-bottom: 20px !important;
}

/* Footer */
.footer {
    text-align: center;
    padding: 20px;
    color: rgba(255, 255, 255, 0.8);
    font-size: 14px;
    margin-top: 20px;
}

/* Responsive */
@media (max-width: 768px) {
    .custom-header h1 {
        font-size: 1.8em !important;
    }

    button {
        padding: 8px 16px !important;
    }
}

/* Scrollbar */
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 10px;
}

::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 10px;
}
"""

# ===============================
# INTERFACE GRADIO
# ===============================
with gr.Blocks(title="Zola AI Assistant") as demo:
    # États
    username_state = gr.State(value=None)

    # Header
    gr.HTML("""
    <div class="custom-header">
        <h1>🤖 Zola AI Assistant</h1>
        <p>Ton assistant intelligent, toujours prêt à t'aider</p>
        <div class="badge-container">
            <span class="badge">💬 IA Avancée</span>
            <span class="badge">🧠 Mémoire Persistante</span>
            <span class="badge">🔐 Sécurisé</span>
            <span class="badge">🖼️ Analyse d'Images</span>
            <span class="badge">🌤️ Météo</span>
        </div>
    </div>
    """)

    # Section Login
    with gr.Group(elem_classes="login-section"):
        gr.Markdown("### 🔐 Connexion / Inscription")

        with gr.Row():
            username = gr.Textbox(
                placeholder="Nom d'utilisateur",
                label="",
                scale=2
            )
            password = gr.Textbox(
                type="password",
                placeholder="Mot de passe (min. 4 caractères)",
                label="",
                scale=2
            )
            action = gr.Radio(
                ["Login", "Créer"],
                value="Login",
                label="",
                scale=1
            )
            login_btn = gr.Button("🚀 Se connecter", variant="primary", scale=1)

        login_output = gr.Markdown("", show_label=False)

        login_btn.click(
            fn=login_register,
            inputs=[username, password, action],
            outputs=[username_state, login_output]
        )

    # Message de bienvenue
    welcome_msg = gr.Markdown("")


    def update_welcome(username_state):
        return get_greeting(username_state)


    username_state.change(
        fn=update_welcome,
        inputs=[username_state],
        outputs=[welcome_msg]
    )

    # Section Chat
    with gr.Group():
        gr.Markdown("### 💬 Conversation avec Zola")

        # Accordion d'aide
        with gr.Accordion("📖 Guide d'utilisation", open=False):
            gr.Markdown("""
            ### 🎯 **Fonctionnalités disponibles**

            | Fonction | Exemple | Description |
            |----------|---------|-------------|
            | 💬 **Conversation** | "Parle-moi de Python" | Discussion libre |
            | 📝 **Rappels** | "Rappelle-moi d'appeler maman" | Crée des rappels |
            | 👤 **Profil** | "Je m'appelle Thomas" | Sauvegarde ton nom |
            | 🌤️ **Météo** | "Quel temps fait-il ?" | Météo en temps réel |
            | 🖼️ **Analyse image** | Upload une image | Décrit et analyse |

            ### 🖼️ **Analyse d'image**
            - **Description** : Upload sans texte
            - **Texte** : "Quel texte ?"
            - **Objets** : "Quels objets ?"
            - **Personnes** : "Décris les personnes"
            - **Question** : "Y a-t-il un chien ?"
            """)

        # Chatbot
        chatbot = gr.Chatbot(
            height=550,
            label="Conversation avec Zola",
            show_label=False
        )

        # Zone de message avec upload d'image
        with gr.Row():
            with gr.Column(scale=4):
                msg = gr.Textbox(
                    placeholder="💬 Écris ton message ici... ou upload une image à analyser",
                    label="",
                    lines=2
                )
            with gr.Column(scale=1):
                image_upload = gr.Image(
                    type="filepath",
                    label="📸 Uploader une image",
                    height=80
                )
            with gr.Column(scale=1):
                send_btn = gr.Button("📤 Envoyer", variant="primary")

        # Boutons d'action
        with gr.Row():
            clear_btn = gr.Button("🗑️ Effacer l'historique", size="sm")
            status_btn = gr.Button("📊 Voir le statut", size="sm")
            weather_btn = gr.Button("🌤️ Météo", size="sm")

    # Footer
    gr.HTML("""
    <div class="footer">
        <p>🤖 Zola AI Assistant v3.0 | Propulsé par Mistral AI</p>
        <p style="font-size: 12px; margin-top: 8px;">💡 Upload une image pour l'analyser | Utilise les commandes rapides</p>
    </div>
    """)

    # ========== CONNEXIONS ==========

    # Envoi de message avec image
    send_btn.click(
        fn=chat_with_image,
        inputs=[msg, image_upload, chatbot, username_state],
        outputs=[msg, chatbot, login_output]
    )

    # Envoi avec Entrée
    msg.submit(
        fn=chat_with_image,
        inputs=[msg, image_upload, chatbot, username_state],
        outputs=[msg, chatbot, login_output]
    )

    # Effacer l'historique
    clear_btn.click(
        fn=clear_chat_history,
        inputs=[username_state],
        outputs=[login_output, chatbot]
    )

    # Voir le statut
    status_btn.click(
        fn=show_status,
        inputs=[username_state],
        outputs=[login_output]
    )

    # Météo
    weather_btn.click(
        fn=get_weather_info,
        inputs=[username_state],
        outputs=[login_output]
    )

# ===============================
# LANCEMENT
# ===============================
if __name__ == "__main__":
    print("🚀 Lancement de Zola AI Assistant v3.0...")
    print("💡 Accède à l'application sur http://localhost:7860")

    if __name__ == "__main__":
        import os

        port = int(os.environ.get("PORT", 7860))
        demo.launch(server_name="0.0.0.0", server_port=port)