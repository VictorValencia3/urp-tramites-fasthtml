from fasthtml import create_app
from flask import request, send_file
from werkzeug.utils import secure_filename
from datetime import datetime
import os
from bson.objectid import ObjectId

from config import PDF_DIR, WORD_DIR, EXCEL_DIR, ALLOWED_EXTENSIONS, MAX_CONTENT_LENGTH, SECRET_KEY
from db import ensure_indexes, get_alumnos_collection, get_tramites_collection, insert_alumno, insert_tramite, find_alumno_by_id
import pandas as pd
from io import BytesIO
import mimetypes

# Optional weasyprint
try:
	from weasyprint import HTML
	WEASYPRINT_AVAILABLE = True
except Exception:
	WEASYPRINT_AVAILABLE = False
try:
	import pdfkit
	PDFKIT_AVAILABLE = True
except Exception:
	PDFKIT_AVAILABLE = False
WKHTMLTOPDF_PATH = os.environ.get('WKHTMLTOPDF_PATH')
PDFKIT_CONFIG = None
if PDFKIT_AVAILABLE:
	try:
		# If user provided a path to wkhtmltopdf binary, configure pdfkit with it.
		if WKHTMLTOPDF_PATH:
			PDFKIT_CONFIG = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_PATH)
		else:
			# Try default configuration; may raise if binary not found.
			try:
				PDFKIT_CONFIG = pdfkit.configuration()
			except Exception:
				PDFKIT_CONFIG = None
	except Exception:
		PDFKIT_CONFIG = None
app = create_app(__name__)
app.app.config.from_object('config')
app.app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
app.app.secret_key = SECRET_KEY

ensure_indexes()


def allowed_file(filename):
	ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
	return ext in ALLOWED_EXTENSIONS

def save_upload(file, tipo):
	filename = secure_filename(file.filename)
	ext = filename.rsplit('.', 1)[-1].lower()
	subdir = ALLOWED_EXTENSIONS.get(ext)
	if not subdir:
		return None
	timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
	stored_name = f"{timestamp}_{filename}"
	if subdir == 'pdf':
		dest = os.path.join(PDF_DIR, stored_name)
	elif subdir == 'word':
		dest = os.path.join(WORD_DIR, stored_name)
	else:
		dest = os.path.join(EXCEL_DIR, stored_name)
	file.save(dest)
	return dest

@app.route('/')
def index():
	return app.render_template('index.html')


@app.route('/alumnos')
def alumnos_list():
	alumnos = list(get_alumnos_collection().find())
	return app.render_template('alumnos/list.html', alumnos=alumnos)


@app.route('/alumnos/nuevo')
def alumnos_new():
	return app.render_template('alumnos/new.html')

@app.route('/alumnos/crear', methods=['POST'])
def alumnos_create():
	required = ['codigo', 'dni', 'nombres', 'apellidos', 'correoInstitucional']
	data = {k: request.form.get(k) for k in request.form}
	errors = []
	for r in required:
		if not data.get(r):
			errors.append(f"{r} es obligatorio")
	if errors:
		for e in errors:
			app.flash(e, 'error')
		return app.redirect('/alumnos/nuevo')
	try:
		insert_alumno(data)
		app.flash('Alumno guardado', 'success')
	except Exception as ex:
		app.flash(f"Error al guardar alumno: {ex}", 'error')
	return app.redirect('/alumnos')

@app.route('/tramites')
def tramites_list():
	tramites_db = get_tramites_collection()
	alumnos_col = get_alumnos_collection()
	tramites = []
	for t in tramites_db.find():
		alumno = alumnos_col.find_one({'_id': t['alumno_id']}) if isinstance(t.get('alumno_id'), ObjectId) else alumnos_col.find_one({'_id': ObjectId(t['alumno_id'])})
		t['alumno_nombres'] = alumno.get('nombres') if alumno else ''
		t['alumno_codigo'] = alumno.get('codigo') if alumno else ''
		tramites.append(t)
	return app.render_template('tramites/list.html', tramites=tramites)

@app.route('/tramites/nuevo')
def tramites_new():
	alumnos = list(get_alumnos_collection().find())
	return app.render_template('tramites/new.html', alumnos=alumnos)


@app.route('/tramites/crear', methods=['POST'])
def tramites_create():
	archivo = request.files.get('archivo')
	alumno_id = request.form.get('alumno_id')
	tipoArchivo = request.form.get('tipoArchivo')
	area = request.form.get('area')
	fechaRecepcion = request.form.get('fechaRecepcion')
	observaciones = request.form.get('observaciones')

	if not archivo or archivo.filename == '':
		app.flash('Debe subir un archivo', 'error')
		return app.redirect('/tramites/nuevo')
	if not allowed_file(archivo.filename):
		app.flash('Archivo no permitido', 'error')
		return app.redirect('/tramites/nuevo')
	path = save_upload(archivo, tipoArchivo)
	if not path:
		app.flash('Error al guardar archivo', 'error')
		return app.redirect('/tramites/nuevo')

	doc = {
		'alumno_id': ObjectId(alumno_id),
		'nombreArchivo': archivo.filename,
		'rutaArchivo': path,
		'tipoArchivo': tipoArchivo,
		'estado': 'POR_CUMPLIR',
		'area': area,
		'fechaRecepcion': fechaRecepcion,
		'observaciones': observaciones,
	}
	try:
		insert_tramite(doc)
		app.flash('Tramite registrado', 'success')
	except Exception as ex:
		app.flash(f"Error al registrar tramite: {ex}", 'error')
	return app.redirect('/tramites')

@app.route('/tramites/archivo/<id>')
def tramites_archivo(id):
	tramites = get_tramites_collection().find_one({'_id': ObjectId(id)})
	if not tramites:
		app.flash('Archivo no encontrado', 'error')
		return app.redirect('/tramites')
	ruta = tramites.get('rutaArchivo')
	if not ruta or not os.path.exists(ruta):
		app.flash('Archivo inexistente', 'error')
		return app.redirect('/tramites')
	mime_type, _ = mimetypes.guess_type(ruta)
	return send_file(ruta, as_attachment=True, mimetype=mime_type)

@app.route('/tramites/estado/<id>', methods=['POST'])
def tramites_estado(id):
	nuevo = request.form.get('nuevo_estado')
	if nuevo not in ('POR_CUMPLIR', 'CUMPLIDO'):
		app.flash('Estado inválido', 'error')
		return app.redirect('/tramites')
	res = get_tramites_collection().update_one({'_id': ObjectId(id)}, {'$set': {'estado': nuevo}})
	app.flash('Estado actualizado', 'success')
	return app.redirect('/tramites')

@app.route('/alumnos/eliminar/<id>', methods=['POST'])
def alumnos_eliminar(id):
	try:
		result = get_alumnos_collection().delete_one({'_id': ObjectId(id)})
		if result.deleted_count > 0:
			# Also delete associated tramites
			get_tramites_collection().delete_many({'alumno_id': ObjectId(id)})
			app.flash('Alumno y sus trámites eliminados', 'success')
		else:
			app.flash('Alumno no encontrado', 'error')
	except Exception as ex:
		app.flash(f"Error al eliminar alumno: {ex}", 'error')
	return app.redirect('/alumnos')

@app.route('/tramites/eliminar/<id>', methods=['POST'])
def tramites_eliminar(id):
	try:
		result = get_tramites_collection().delete_one({'_id': ObjectId(id)})
		if result.deleted_count > 0:
			app.flash('Trámite eliminado', 'success')
		else:
			app.flash('Trámite no encontrado', 'error')
	except Exception as ex:
		app.flash(f"Error al eliminar trámite: {ex}", 'error')
	return app.redirect('/tramites')

@app.route('/reportes/excel')
def reportes_excel():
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
	b = BytesIO()
	with pd.ExcelWriter(b, engine='openpyxl') as writer:
		df.to_excel(writer, index=False, sheet_name='Tramites')
	b.seek(0)
	return send_file(b, as_attachment=True, download_name='reportes_tramites.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


@app.route('/reportes/pdf')
def reportes_pdf():
	tramites = list(get_tramites_collection().find())
	alumnos = {a['_id']: a for a in get_alumnos_collection().find()}
	# Render the same HTML table via a lightweight template
	rows = []
	for t in tramites:
		a = alumnos.get(t['alumno_id'])
		rows.append({
			'alumno': f"{a.get('nombres')} {a.get('apellidos')}",
			'codigo': a.get('codigo'),
			'documento': t.get('nombreArchivo'),
			'tipo': t.get('tipoArchivo'),
			'estado': t.get('estado'),
			'fechaRecepcion': t.get('fechaRecepcion'),
			'area': t.get('area')
		})
	html = app.render_template('reportes_html.html', rows=rows)
	if WEASYPRINT_AVAILABLE:
		pdf = HTML(string=html).write_pdf()
		return send_file(BytesIO(pdf), as_attachment=True, download_name='reportes_tramites.pdf', mimetype='application/pdf')
	if PDFKIT_AVAILABLE:
		try:
			# Use configured path if available.
			pdf = pdfkit.from_string(html, False, configuration=PDFKIT_CONFIG)
			return send_file(BytesIO(pdf), as_attachment=True, download_name='reportes_tramites.pdf', mimetype='application/pdf')
		except OSError as e:
			# Common error: wkhtmltopdf binary not found
			app.flash('Error generando PDF: no se encontró wkhtmltopdf. Instale wkhtmltopdf y añádalo al PATH, o establezca la variable de entorno WKHTMLTOPDF_PATH con la ruta al ejecutable.', 'error')
			return app.redirect('/')
		except Exception as e:
			app.flash(f'Error generando PDF: {e}', 'error')
			return app.redirect('/')
	app.flash('No hay motor PDF disponible — instale weasyprint o pdfkit (con wkhtmltopdf)', 'error')
	return app.redirect('/')
	return send_file(BytesIO(pdf), as_attachment=True, download_name='reportes_tramites.pdf', mimetype='application/pdf')


if __name__ == '__main__':
	app.run(debug=True)
