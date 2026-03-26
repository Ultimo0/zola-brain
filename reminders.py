# reminders.py
from database import Session, User, Reminder
from typing import List, Dict

def get_user_id(username: str) -> int:
    session = Session()
    try:
        user = session.query(User).filter_by(username=username).first()
        return user.id if user else None
    finally:
        session.close()

def add_reminder(username: str, text: str) -> Dict:
    user_id = get_user_id(username)
    if not user_id:
        return None
    session = Session()
    try:
        reminder = Reminder(user_id=user_id, text=text)
        session.add(reminder)
        session.commit()
        return {"id": reminder.id, "text": reminder.text, "done": reminder.done}
    finally:
        session.close()

def get_reminders(username: str, only_active: bool = True) -> List[Dict]:
    user_id = get_user_id(username)
    if not user_id:
        return []
    session = Session()
    try:
        query = session.query(Reminder).filter_by(user_id=user_id)
        if only_active:
            query = query.filter_by(done=False)
        reminders = query.order_by(Reminder.created_at).all()
        return [{"id": r.id, "text": r.text, "done": r.done} for r in reminders]
    finally:
        session.close()

def mark_reminder_done(username: str, reminder_id: int) -> bool:
    user_id = get_user_id(username)
    if not user_id:
        return False
    session = Session()
    try:
        reminder = session.query(Reminder).filter_by(id=reminder_id, user_id=user_id).first()
        if reminder:
            reminder.done = True
            session.commit()
            return True
        return False
    finally:
        session.close()

def format_reminders(username: str) -> str:
    reminders = get_reminders(username, only_active=False)
    if not reminders:
        return "📝 Tu n'as aucun rappel pour le moment."

    active = [r for r in reminders if not r["done"]]
    completed = [r for r in reminders if r["done"]]

    message = "📋 **Tes rappels :**\n\n"
    if active:
        message += "⏳ **En attente :**\n"
        for r in active:
            message += f"  • `{r['id']}` - {r['text']}\n"
    if completed:
        message += "\n✅ **Terminés :**\n"
        for r in completed[-5:]:
            message += f"  • {r['text']}\n"
    message += "\n💡 Pour marquer un rappel comme fait : `fait 0`"
    return message