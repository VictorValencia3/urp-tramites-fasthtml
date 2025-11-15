# URP Tramites

App mínima para registrar alumnos y gestionar trámites (PDF/Word/Excel).

Instalación rápida:
```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Variables (archivo `.env`):
- `MONGO_URI` (por defecto: `mongodb://localhost:27017`)
- `DB_NAME` (ej.: `IA`)
- `SECRET_KEY`

Arrancar:
```powershell
python app.py
```

Nota: la exportación a PDF requiere `wkhtmltopdf` en PATH o `WeasyPrint`.

