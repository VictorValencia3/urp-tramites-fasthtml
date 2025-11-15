================================================================================
URP TRAMITES - SISTEMA WEB DE GESTIÓN DE ALUMNOS Y TRÁMITES
================================================================================

DESCRIPCIÓN DEL PROYECTO:
Sistema web desarrollado con FastHTML (Flask wrapper) y MongoDB para:
- Registrar alumnos (CRUD)
- Gestionar trámites (PDF/Word/Excel)
- Generar reportes en Excel y PDF
- Interfaz con temática verde y blanca (URP)

================================================================================
REQUISITOS TÉCNICOS:
================================================================================

1. PYTHON:
   - Versión: 3.8 o superior
   - Descargar desde: https://www.python.org/downloads/

2. MONGODB:
   Opción A - Local:
   - Descargar desde: https://www.mongodb.com/try/download/community
   - Instalar y ejecutar el servicio mongod
   
   Opción B - MongoDB Atlas (Recomendado - Cloud):
   - Crear cuenta en: https://www.mongodb.com/cloud/atlas
   - Crear cluster gratuito
   - Obtener connection string (MONGO_URI)

3. GIT:
   - Descargar desde: https://git-scm.com/download/win
   - Para clonar el repositorio

4. GITHUB DESKTOP (Opcional):
   - Para gestionar el repositorio de forma visual

================================================================================
PASOS DE INSTALACIÓN:
================================================================================

PASO 1: Clonar el repositorio
------------------------------
Abrir PowerShell o CMD y ejecutar:

git clone https://github.com/VictorValencia3/urp-tramites-fasthtml.git
cd urp-tramites-fasthtml


PASO 2: Crear entorno virtual
------------------------------
python -m venv .venv
.\.venv\Scripts\Activate.ps1

(Si está en Mac/Linux usar: source .venv/bin/activate)


PASO 3: Instalar dependencias
------------------------------
pip install -r requirements.txt

Este comando instalará:
- Flask (framework web)
- pymongo (conector MongoDB)
- pandas (para reportes Excel)
- openpyxl (generador de Excel)
- pdfkit/weasyprint (generadores de PDF)
- Jinja2 (motor de templates)
- python-dotenv (variables de entorno)
- Y más...


PASO 4: Configurar la base de datos
------------------------------------
Crear archivo ".env" en la raíz del proyecto con:

    MONGO_URI=mongodb://localhost:27017
    DB_NAME=IA
    SECRET_KEY=tu-clave-secreta-aqui

O si usas MongoDB Atlas:

    MONGO_URI=mongodb+srv://usuario:password@cluster.mongodb.net/?retryWrites=true&w=majority
    DB_NAME=IA
    SECRET_KEY=tu-clave-secreta-aqui


PASO 5: Iniciar MongoDB
-----------------------
Si es MongoDB local:
    mongod

Si es MongoDB Atlas: No necesita pasos, solo internet.


PASO 6: Ejecutar la aplicación
------------------------------
Con el entorno virtual activado:

python app.py

La app estará disponible en: http://127.0.0.1:5000


PASO 7: Acceder a la aplicación
--------------------------------
Abrir navegador e ir a: http://127.0.0.1:5000

Menú disponible:
- Alumnos: Ver lista, registrar nuevos, eliminar
- Trámites: Gestionar documentos, cambiar estado
- Reportes: Exportar Excel/PDF

================================================================================
ESTRUCTURA DEL PROYECTO:
================================================================================

app.py                  - Aplicación principal con rutas Flask
config.py               - Configuración (directorios, variables env)
db.py                   - Conexión y funciones MongoDB
requirements.txt        - Dependencias Python
.env                    - Variables de entorno (crear)
.env.example            - Plantilla de variables
.gitignore              - Archivos ignorados por Git

fasthtml/
  __init__.py           - Wrapper minimalista de FastHTML sobre Flask

templates/
  base.html             - Template base (navbar, layout)
  index.html            - Página principal
  alumnos/
    list.html           - Listado de alumnos
    new.html            - Formulario nuevo alumno
  tramites/
    list.html           - Listado de trámites
    new.html            - Formulario nuevo trámite
  reportes_html.html    - Template para PDF

static/css/
  styles.css            - Estilos CSS (tema verde URP)

scripts/
  test_db.py            - Script para probar conexión MongoDB
  seed_demo.py          - Script para insertar datos de prueba
  gen_reports.py        - Script para generar reportes

uploads/
  pdf/                  - Almacenamiento de PDFs
  word/                 - Almacenamiento de documentos Word
  excel/                - Almacenamiento de archivos Excel

================================================================================
DATOS DE PRUEBA (OPCIONAL):
================================================================================

Para poblar la base de datos con datos de demo, ejecutar:

python scripts/seed_demo.py

Esto creará:
- 1 alumno de prueba
- 1 trámite asociado
- 1 archivo PDF de demo


VERIFICAR CONEXIÓN A BD:

python scripts/test_db.py

Mostrará:
- Conexión a MongoDB
- Base de datos: IA
- Colecciones y cantidad de documentos

================================================================================
MONGODB:
================================================================================

1. Seleccionar/crear la BD
use IA;
2. Crear colección alumnos con schema validator
db.createCollection("alumnos", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: [
        "codigo",
        "dni",
        "nombres",
        "apellidos",
        "correoInstitucional",
        "ciclo",
        "facultad",
        "carrera",
        "estado",
        "fechaRegistro"
      ],
      properties: {
        codigo: {
          bsonType: "string",
          description: "Código único del alumno"
        },
        dni: {
          bsonType: "string",
          description: "DNI único"
        },
        nombres: {
          bsonType: "string"
        },
        apellidos: {
          bsonType: "string"
        },
        correoInstitucional: {
          bsonType: "string"
        },
        ciclo: {
          bsonType: ["int", "string"],
          description: "Número o texto del ciclo"
        },
        facultad: {
          bsonType: "string"
        },
        carrera: {
          bsonType: "string"
        },
        celular: {
          bsonType: "string",
          description: "Opcional"
        },
        estado: {
          bsonType: "string",
          enum: ["ACTIVO", "INACTIVO"]
        },
        fechaIngreso: {
          bsonType: ["string", "date"],
          description: "Opcional: semestre o fecha"
        },
        fechaRegistro: {
          bsonType: "date"
        }
      }
    }
  }
});

3. Crear índices recomendados
db.alumnos.createIndex({ codigo: 1 }, { unique: true });
db.alumnos.createIndex({ dni: 1 }, { unique: true });
db.alumnos.createIndex({ correoInstitucional: 1 }, { unique: true });

db.alumnos.createIndex({ facultad: 1 });
db.alumnos.createIndex({ carrera: 1 });
db.alumnos.createIndex({ ciclo: 1 });
db.alumnos.createIndex({ estado: 1 });

4. Insertar un ejemplo
db.alumnos.insertOne({
  codigo: "202310123",
  dni: "12345678",
  nombres: "Juan Carlos",
  apellidos: "Pérez López",
  correoInstitucional: "juan.perez@urp.edu.pe",
  ciclo: 6,
  facultad: "Ingeniería",
  carrera: "Ingeniería Informática",
  celular: "987654321",
  estado: "ACTIVO",
  fechaIngreso: "2023-2",
  fechaRegistro: new Date()
});
5. Crear colección tramites
db.createCollection("tramites", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: [
        "alumno_id",
        "nombreArchivo",
        "rutaArchivo",
        "tipoArchivo",
        "estado",
        "area",
        "fechaRecepcion",
        "fechaRegistro"
      ],
      properties: {
        alumno_id: {
          bsonType: "objectId",
          description: "Referencia al alumno"
        },
        nombreArchivo: {
          bsonType: "string"
        },
        rutaArchivo: {
          bsonType: "string",
          description: "Ruta donde se guarda el archivo en el servidor"
        },
        tipoArchivo: {
          bsonType: "string",
          enum: ["PDF", "WORD", "EXCEL"],
          description: "Tipo del archivo"
        },
        estado: {
          bsonType: "string",
          enum: ["POR_CUMPLIR", "CUMPLIDO"]
        },
        area: {
          bsonType: "string",
          description: "Área que recibe el documento"
        },
        fechaRecepcion: {
          bsonType: "date"
        },
        fechaRegistro: {
          bsonType: "date"
        },
        observaciones: {
          bsonType: "string",
          description: "Opcional: notas adicionales"
        }
      }
    }
  }
});

6. Índices recomendados
db.tramites.createIndex({ alumno_id: 1 });
db.tramites.createIndex({ estado: 1 });
db.tramites.createIndex({ area: 1 });
db.tramites.createIndex({ fechaRecepcion: 1 });
db.tramites.createIndex({ tipoArchivo: 1 });

================================================================================
FUNCIONALIDADES PRINCIPALES:
================================================================================

ALUMNOS:
✓ Listar alumnos
✓ Crear nuevo alumno
✓ Eliminar alumno (y sus trámites asociados)

TRÁMITES:
✓ Listar trámites
✓ Crear nuevo trámite con carga de archivo
✓ Descargar archivo del trámite
✓ Cambiar estado (POR_CUMPLIR ↔ CUMPLIDO)
✓ Eliminar trámite

REPORTES:
✓ Exportar a Excel con tabla de todos los trámites
✓ Exportar a PDF con tabla de todos los trámites

INTERFAZ:
✓ Diseño responsivo (Bootstrap 5)
✓ Tema verde y blanco (Universidad Ricardo Palma)
✓ Navegación intuitiva
✓ Alertas de éxito/error

================================================================================
SOLUCIÓN DE PROBLEMAS:
================================================================================

ERROR: "No module named 'db'"
→ Asegúrate de ejecutar desde la raíz del proyecto
→ Verifica que el entorno virtual esté activado

ERROR: "Connection refused - MongoDB not running"
→ Inicia MongoDB: mongod
→ O verifica MONGO_URI en .env

ERROR: "ModuleNotFoundError: No module named 'flask'"
→ Ejecuta: pip install -r requirements.txt
→ Verifica que estés en el entorno virtual (.venv)

ERROR: "Port 5000 already in use"
→ Otra app está usando el puerto
→ Cambiar puerto en app.py: app.run(debug=True, port=5001)

ERROR: "wkhtmltopdf not found" (al generar PDF)
→ Descargar desde: https://wkhtmltopdf.org/
→ O instalar con Chocolatey: choco install wkhtmltopdf

================================================================================
CONTACTO Y SOPORTE:
================================================================================

Repositorio: https://github.com/VictorValencia3/urp-tramites-fasthtml
Autor: Valencia Gomez Victor

================================================================================
