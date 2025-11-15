"""Generate Excel and PDF reports from DB without running the web server.
Usage: python scripts/gen_reports.py
"""
from dotenv import load_dotenv
load_dotenv()
from db import get_tramites_collection, get_alumnos_collection
import pandas as pd
from io import BytesIO
import os
try:
    import pdfkit
    PDFKIT_AVAILABLE = True
except Exception:
    PDFKIT_AVAILABLE = False
from config import PDF_DIR

def gen_excel(out_path='reportes_tramites.xlsx'):
    tramites = list(get_tramites_collection().find())
    alumnos = {a['_id']: a for a in get_alumnos_collection().find()}
    rows = []
    for t in tramites:
        a = alumnos.get(t['alumno_id'])
        rows.append({
            'Alumno': f"{a.get('nombres')} {a.get('apellidos')}",
            'Código': a.get('codigo'),
            'Documento': t.get('nombreArchivo'),
            'Tipo': t.get('tipoArchivo'),
            'Estado': t.get('estado'),
            'Fecha recepción': t.get('fechaRecepcion'),
            'Área': t.get('area'),
        })
    df = pd.DataFrame(rows)
    df.to_excel(out_path, index=False)
    print('Excel written to', out_path)


def gen_pdf(out_path='reportes_tramites.pdf'):
    # Minimal HTML table
    tramites = list(get_tramites_collection().find())
    alumnos = {a['_id']: a for a in get_alumnos_collection().find()}
    html = '<html><body><h3>Reporte</h3><table border="1"><tr><th>Alumno</th><th>Codigo</th><th>Documento</th></tr>'
    for t in tramites:
        a = alumnos.get(t['alumno_id'])
        html += f"<tr><td>{a.get('nombres')} {a.get('apellidos')}</td><td>{a.get('codigo')}</td><td>{t.get('nombreArchivo')}</td></tr>"
    html += '</table></body></html>'

    if PDFKIT_AVAILABLE:
        try:
            pdf = pdfkit.from_string(html, out_path)
            print('PDF written to', out_path)
        except Exception as e:
            print('pdfkit error:', e)
    else:
        print('pdfkit not available; cannot generate PDF here')


if __name__ == '__main__':
    gen_excel()
    gen_pdf()
