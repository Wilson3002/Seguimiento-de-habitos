import json
import os
import secrets
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser

from werkzeug.serving import make_server

HOST = "127.0.0.1"
PORT = 5000
URL = f"http://{HOST}:{PORT}"


def habittrack_is_running():
    try:
        with urllib.request.urlopen(f"{URL}/healthz", timeout=1) as response:
            payload = json.loads(response.read().decode("utf-8"))
            return response.status == 200 and payload.get("service") == "HabitTrack"
    except (urllib.error.URLError, TimeoutError, ValueError):
        return False


def port_is_open():
    with socket.socket() as connection:
        connection.settimeout(.5)
        return connection.connect_ex((HOST, PORT)) == 0


def open_browser_when_ready(enabled):
    if not enabled:
        return
    for _ in range(100):
        if habittrack_is_running():
            webbrowser.open(URL)
            print(f"HabitTrack está disponible en {URL}")
            return
        time.sleep(.15)
    print("El servidor no respondió a tiempo; abre la dirección local cuando esté disponible.")


def main():
    open_browser = "--no-browser" not in sys.argv
    if habittrack_is_running():
        print(f"Ya hay una instancia de HabitTrack en {URL}.")
        if open_browser:
            webbrowser.open(URL)
        return 0
    if port_is_open():
        print(f"El puerto {PORT} está ocupado por otro servicio. HabitTrack no inició otro servidor.")
        return 1

    os.environ.setdefault("HABITTRACK_SECRET_KEY", secrets.token_hex(32))
    from app import app

    try:
        server = make_server(HOST, PORT, app, threaded=True)
    except OSError:
        # Another launcher may have claimed the port between the check and bind.
        for _ in range(30):
            if habittrack_is_running():
                if open_browser:
                    webbrowser.open(URL)
                return 0
            time.sleep(.2)
        print(f"No fue posible iniciar el servidor local en {URL}.")
        return 1

    threading.Thread(target=open_browser_when_ready, args=(open_browser,), daemon=True).start()
    print(f"HabitTrack iniciando en {URL}. Presiona Ctrl+C para detenerlo.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nCerrando HabitTrack...")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
