import pymongo
from pymongo import MongoClient, ASCENDING
from bson.objectid import ObjectId
from datetime import datetime
from dotenv import load_dotenv
import os
from config import MONGO_URI, DB_NAME

load_dotenv()

client = MongoClient(MONGO_URI)
db = client[DB_NAME]


def ensure_indexes():
	"""Create indexes for alumnos and tramites collections."""
	alumnos = db.alumnos
	tramites = db.tramites

	# Unique indexes
	try:
		alumnos.create_index([('codigo', ASCENDING)], unique=True)
		alumnos.create_index([('dni', ASCENDING)], unique=True)
		alumnos.create_index([('correoInstitucional', ASCENDING)], unique=True)
	except Exception as e:
		# If indexes already exist or duplicates exist, log a warning but continue.
		print(f"Warning: could not create unique indexes on 'alumnos': {e}")

	# Normal indexes
	alumnos.create_index([('facultad', ASCENDING)])
	alumnos.create_index([('carrera', ASCENDING)])
	alumnos.create_index([('ciclo', ASCENDING)])
	alumnos.create_index([('estado', ASCENDING)])

	# Tramites indexes
	try:
		tramites.create_index([('alumno_id', ASCENDING)])
		tramites.create_index([('estado', ASCENDING)])
		tramites.create_index([('area', ASCENDING)])
		tramites.create_index([('fechaRecepcion', ASCENDING)])
		tramites.create_index([('tipoArchivo', ASCENDING)])
	except Exception as e:
		print(f"Warning: could not create indexes on 'tramites': {e}")


def get_alumnos_collection():
	return db.alumnos


def get_tramites_collection():
	return db.tramites


def insert_alumno(data: dict):
	data['fechaRegistro'] = data.get('fechaRegistro', datetime.utcnow())
	return db.alumnos.insert_one(data)


def insert_tramite(data: dict):
	data['fechaRegistro'] = data.get('fechaRegistro', datetime.utcnow())
	return db.tramites.insert_one(data)


def find_alumno_by_id(_id):
	if not ObjectId.is_valid(_id):
		return None
	return db.alumnos.find_one({'_id': ObjectId(_id)})

