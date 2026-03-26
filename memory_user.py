from database import Session, User, Profile
from typing import Optional
import re

def get_user_id(username: str) -> Optional[int]:
    session = Session()
    try:
        user = session.query(User).filter_by(username=username).first()
        return user.id if user else None
    finally:
        session.close()

def _get_or_create_profile(user_id: int):
    session = Session()
    try:
        profile = session.query(Profile).filter_by(user_id=user_id).first()
        if not profile:
            profile = Profile(user_id=user_id)
            session.add(profile)
            session.flush()
            session.commit()
        return profile, session
    except:
        session.rollback()
        raise

def save_name(username: str, text: str) -> Optional[str]:
    user_id = get_user_id(username)
    if not user_id:
        return None

    patterns = [
        r"je m'appelle\s+(\w+)",
        r"mon nom est\s+(\w+)",
        r"mon prénom est\s+(\w+)",
        r"moi c'est\s+(\w+)",
        r"appelle\s+(\w+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            name = match.group(1).capitalize()
            if name:
                profile, session = _get_or_create_profile(user_id)
                try:
                    profile.name = name
                    session.commit()
                    return name
                finally:
                    session.close()
    return None

def get_name(username: str) -> Optional[str]:
    user_id = get_user_id(username)
    if not user_id:
        return None
    session = Session()
    try:
        profile = session.query(Profile).filter_by(user_id=user_id).first()
        return profile.name if profile else None
    finally:
        session.close()

def save_city(username: str, text: str) -> Optional[str]:
    user_id = get_user_id(username)
    if not user_id:
        return None

    patterns = [
        r"je suis à\s+(\w+)",
        r"j'habite à\s+(\w+)",
        r"ma ville est\s+(\w+)",
        r"ville\s+(\w+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            city = match.group(1).capitalize()
            if city:
                profile, session = _get_or_create_profile(user_id)
                try:
                    profile.city = city
                    session.commit()
                    return city
                finally:
                    session.close()
    return None

def get_city(username: str) -> Optional[str]:
    user_id = get_user_id(username)
    if not user_id:
        return None
    session = Session()
    try:
        profile = session.query(Profile).filter_by(user_id=user_id).first()
        return profile.city if profile else None
    finally:
        session.close()