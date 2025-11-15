"""
Small script to test MongoDB connection and show collections and counts.
Run: .\.venv\Scripts\Activate.ps1 then python scripts/test_db.py
"""
from dotenv import load_dotenv
from db import db
import os

load_dotenv()

print('Mongo Connected to:', db.client.address if hasattr(db, 'client') else 'Unknown')
print('Database:', db.name)
print('Collections:')
for c in db.list_collection_names():
    count = db[c].count_documents({})
    print(f" - {c}: {count} documents")

# Show some sample from 'alumnos' if present
if 'alumnos' in db.list_collection_names():
    print('\nA sample alumno:')
    sample = db.alumnos.find_one() if db.alumnos.count_documents({}) else None
    print(sample)
else:
    print('\nNo collection named alumnos found')
