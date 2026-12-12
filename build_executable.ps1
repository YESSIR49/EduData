$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "No existe .venv. Cree el entorno con: py -3.14 -m venv .venv"
}

& $python -m pip install -r requirements-build.txt
& $python -m PyInstaller `
    --name EduData `
    --onefile `
    --console `
    --noconfirm `
    --clean `
    --add-data "app.py;." `
    --add-data "edudata\__init__.py;edudata" `
    --add-data "edudata\conexion.py;edudata" `
    --add-data "edudata\crud_estudiantes.py;edudata" `
    --add-data "edudata\gestionar_dataset.py;edudata" `
    --add-data "Datos;Datos" `
    --add-data "imagenes;imagenes" `
    --collect-all streamlit `
    --collect-all altair `
    --collect-all sklearn `
    --hidden-import pymysql `
    --hidden-import edudata.conexion `
    --hidden-import edudata.crud_estudiantes `
    --hidden-import edudata.gestionar_dataset `
    --collect-submodules edudata `
    launcher.py
