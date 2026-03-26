#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de migration des mots de passe existants vers des hashs.
À exécuter UNE SEULE FOIS après avoir modifié auth.py et database.py.
"""

from database import Session, User
from werkzeug.security import generate_password_hash

def migrate():
    session = Session()
    users = session.query(User).all()
    count = 0
    for user in users:
        # Si le mot de passe n'est pas déjà un hash (pas commencer par 'pbkdf2:')
        if not user.password.startswith('pbkdf2:'):
            user.password = generate_password_hash(user.password)
            count += 1
            print(f"✅ Hash mis à jour pour {user.username}")
    session.commit()
    session.close()
    print(f"Migration terminée. {count} utilisateur(s) traité(s).")

if __name__ == "__main__":
    migrate()