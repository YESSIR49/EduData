import sys
import threading
import time
import urllib.request
import webbrowser
import socket
from pathlib import Path

import edudata.conexion
import edudata.crud_estudiantes
import edudata.gestionar_dataset
from streamlit.web import cli

sys.modules["conexion"] = edudata.conexion
sys.modules["crud_estudiantes"] = edudata.crud_estudiantes
sys.modules["gestionar_dataset"] = edudata.gestionar_dataset


def obtener_puerto_libre():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.bind(("127.0.0.1", 0))
        return servidor.getsockname()[1]


def abrir_navegador(puerto):
    url = f"http://localhost:{puerto}"

    for _ in range(60):
        try:
            with urllib.request.urlopen(
                f"{url}/_stcore/health",
                timeout=1,
            ) as respuesta:
                if respuesta.status == 200:
                    webbrowser.open(url)
                    return
        except OSError:
            pass

        time.sleep(0.5)


def main():
    if getattr(sys, "frozen", False):
        app_path = Path(sys._MEIPASS) / "app.py"
    else:
        app_path = Path(__file__).resolve().parent / "app.py"

    puerto = obtener_puerto_libre()

    sys.argv = [
        "streamlit",
        "run",
        "--global.developmentMode=false",
        "--server.address=localhost",
        f"--server.port={puerto}",
        "--server.headless=true",
        "--browser.gatherUsageStats=false",
        str(app_path),
        *sys.argv[1:],
    ]

    threading.Thread(
        target=abrir_navegador,
        args=(puerto,),
        daemon=True,
    ).start()

    cli.main()


if __name__ == "__main__":
    main()
