# memory.py
from database import Session, User, Conversation
from typing import List, Dict

def get_user_id(username: str) -> int:
    session = Session()
    try:
        user = session.query(User).filter_by(username=username).first()
        return user.id if user else None
    finally:
        session.close()

def get_user_history(username: str) -> List[Dict[str, str]]:
    user_id = get_user_id(username)
    if not user_id:
        return []
    session = Session()
    try:
        convs = session.query(Conversation).filter_by(user_id=user_id).order_by(Conversation.created_at).all()
        return [{"role": c.role, "content": c.content} for c in convs]
    finally:
        session.close()

def set_user_history(username: str, history: List[Dict[str, str]]):
    user_id = get_user_id(username)
    if not user_id:
        return
    session = Session()
    try:
        # Supprimer l'ancien historique
        session.query(Conversation).filter_by(user_id=user_id).delete()
        # Ajouter les nouveaux messages
        for msg in history:
            conv = Conversation(user_id=user_id, role=msg["role"], content=msg["content"])
            session.add(conv)
        session.commit()
    finally:
        session.close()