from werkzeug.security import generate_password_hash, check_password_hash
from database import Session, User

def create_user(username: str, password: str):
    """
    Crée un utilisateur avec mot de passe hashé.
    """
    session = Session()
    try:
        if session.query(User).filter_by(username=username).first():
            return False, "Utilisateur déjà existant"
        hashed = generate_password_hash(password)
        user = User(username=username, password=hashed)
        session.add(user)
        session.flush()
        session.commit()
        return True, "Compte créé avec succès"
    except Exception as e:
        session.rollback()
        return False, f"Erreur technique : {e}"
    finally:
        session.close()

def check_login(username: str, password: str) -> bool:
    """
    Vérifie les identifiants (mot de passe en clair comparé au hash).
    """
    session = Session()
    try:
        user = session.query(User).filter_by(username=username).first()
        if not user:
            return False
        return check_password_hash(user.password, password)
    finally:
        session.close()