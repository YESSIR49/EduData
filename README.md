# EduData

Aplicacion web en Streamlit para consultar indicadores academicos, administrar estudiantes, explorar modelos de clasificacion y estimar resultados academicos.

## Contenido

- `app.py`: punto de entrada de la interfaz.
- `edudata/`: conexion MariaDB, operaciones CRUD y gestion de datasets/modelos.
- `Datos/`: dataset de origen y preparado, mas los modelos requeridos por la aplicacion.
- `imagenes/`: logo de la interfaz.
- `sql/schema.sql`: crea la base de datos y sus tablas en MariaDB/MySQL.
- `sql/auditoria.sql`: consultas para revisar la calidad de los datos despues de cargarlos.
- `scripts/migrar_datos.py`: importa `Datos/estudiantes.csv` a MariaDB una sola vez.

Se omitieron copias antiguas del programa, entornos virtuales, bases SQLite de pruebas, archivos temporales y respaldos historicos. La aplicacion crea nuevos respaldos en `Respaldos/` cuando se importan datasets.

## Requisitos

- Windows
- Python 3.14
- MariaDB o MySQL local, por ejemplo el que incluye WampServer

## Instalacion y ejecucion

1. Inicia los servicios de WampServer y confirma que MariaDB/MySQL este activo.
2. En phpMyAdmin, importa `sql/schema.sql`. Esto crea la base `edudata` y sus tablas.
3. Abre PowerShell en esta carpeta y crea el entorno e instala las dependencias:

   ```powershell
   py -3.14 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Revisa `edudata/conexion.py`. La configuracion inicial espera host `127.0.0.1`, puerto `3306`, usuario `root`, contrasena vacia y base `edudata`. Ajustala si tu WampServer usa otra contrasena o puerto.
5. Si la base aun no contiene estudiantes, ejecuta la migracion una sola vez:

   ```powershell
   .\.venv\Scripts\python.exe -m scripts.migrar_datos
   ```

6. Inicia la aplicacion:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

7. Abre la direccion que muestre Streamlit, normalmente <http://localhost:8501>. Mantén abierta la ventana de PowerShell mientras la usas.

No vuelvas a ejecutar la migracion si ya hay registros; el script esta pensado para tablas vacias.

## Crear el ejecutable para compartir

El archivo `EduData.exe` incluye Python, las dependencias, los datos y los modelos. No es necesario instalar Python ni las librerías en el equipo donde se ejecutará.

1. Instala las dependencias de desarrollo:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
   ```

2. Genera el ejecutable:

   ```powershell
   .\build_executable.ps1
   ```

3. Comparte únicamente `dist\EduData.exe`.

El equipo destino debe tener WampServer con MariaDB/MySQL activo y la base `edudata` configurada con las mismas credenciales indicadas en `edudata/conexion.py`. El entorno `.venv` y el archivo `Datos/data.csv` no forman parte de la distribución.
