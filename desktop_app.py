from __future__ import annotations

import logging
import os
import socket
import sys
import threading
import time
import webbrowser

import uvicorn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

LOG_PATH = os.path.join(BASE_DIR, "runtime.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("AxioFluxDesktop")


def _find_free_port(host: str = "127.0.0.1", preferred: int = 8765) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((host, preferred))
            return preferred
        except OSError:
            s.bind((host, 0))
            return int(s.getsockname()[1])


def _wait_for_server(host: str, port: int, timeout_s: float = 12.0) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.4):
                return True
        except OSError:
            time.sleep(0.15)
    return False


def main() -> None:
    os.chdir(BASE_DIR)

    try:
        from icon_builder import ICO_PATH, build_ico

        if not os.path.exists(ICO_PATH):
            build_ico(ICO_PATH)
    except Exception as exc:
        logger.warning("Icon generation skipped: %s", exc)

    host = "127.0.0.1"
    port = _find_free_port(host=host, preferred=8765)
    url = f"http://{host}:{port}/"

    config = uvicorn.Config(
        "server:app",
        host=host,
        port=port,
        log_level="warning",
    )
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    if not _wait_for_server(host, port):
        logger.error("AxioFlux+ server did not respond in time on %s", url)
        return

    logger.info("AxioFlux+ running at %s", url)

    try:
        import webview  # type: ignore

        webview.create_window(
            title="AxioFlux+ — Dynamic Industry & Department Intelligence",
            url=url,
            width=1360,
            height=880,
            min_size=(980, 640),
        )
        webview.start()
        server.should_exit = True
    except ImportError:
        webbrowser.open(url)
        try:
            while thread.is_alive():
                time.sleep(0.5)
        except KeyboardInterrupt:
            server.should_exit = True


if __name__ == "__main__":
    main()