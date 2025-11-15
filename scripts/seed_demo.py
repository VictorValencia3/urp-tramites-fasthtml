"""Seed example alumno and tramite and create a dummy PDF file for demo.
Run with: python scripts/seed_demo.py
"""
from dotenv import load_dotenv
load_dotenv()
from config import PDF_DIR
from db import insert_alumno, insert_tramite, get_alumnos_collection
from datetime import datetime
import os

def main():
    # Create alumno
    alumno = {
        'codigo': f'DEMO{int(datetime.utcnow().timestamp())}',
        'dni': f'{int(datetime.utcnow().timestamp()) % 100000000}',
        'nombres': 'Alumno',
        'apellidos': 'Demo',
        'correoInstitucional': f'alumno.demo{int(datetime.utcnow().timestamp())}@urp.edu.pe',
        'ciclo': '2025-2',
        'facultad': 'Facultad Demo',
        'carrera': 'Carrera Demo',
        'estado': 'ACTIVO',
    }
    res = insert_alumno(alumno)
    print('Inserted alumno id:', res.inserted_id)

    # Create dummy PDF file
    os.makedirs(PDF_DIR, exist_ok=True)
    demo_filename = f"demo_file_{res.inserted_id}.pdf"
    demo_path = os.path.join(PDF_DIR, demo_filename)
    with open(demo_path, 'wb') as f:
        f.write(b"%PDF-1.4\n%Dummy PDF file for demo\n")
    print('Created demo file at', demo_path)

    # Create tramite
    tramite = {
        'alumno_id': res.inserted_id,
        'nombreArchivo': demo_filename,
        'rutaArchivo': demo_path,
        'tipoArchivo': 'PDF',
        'estado': 'POR_CUMPLIR',
        'area': 'Administracion',
        'fechaRecepcion': datetime.utcnow(),
        'observaciones': 'Demo seed',
    }
    tres = insert_tramite(tramite)
    print('Inserted tramite id:', tres.inserted_id)

if __name__ == '__main__':
    main()
