import threading
import time
import webbrowser

import uvicorn
from pdfconverter.backend.main import app

HOST = "127.0.0.1"
PORT = 8000


def main():
    server = uvicorn.Server(
        uvicorn.Config(app, host=HOST, port=PORT, log_level="info")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    deadline = time.monotonic() + 30
    while not server.started and thread.is_alive() and time.monotonic() < deadline:
        time.sleep(0.1)

    if not server.started:
        raise RuntimeError("PDF Converter failed to start. Check whether port 8000 is in use.")

    webbrowser.open(f"http://{HOST}:{PORT}")
    try:
        thread.join()
    except KeyboardInterrupt:
        server.should_exit = True
        thread.join(timeout=10)


if __name__ == "__main__":
    main()