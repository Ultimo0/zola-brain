# create_tables.py
from database import Base, engine
Base.metadata.create_all(engine)
print("Tables créées avec succès !")