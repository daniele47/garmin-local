import logging
import sys
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

_LOG = logging.getLogger(__name__)
GUI_DIR = "gui"
SERVER = "127.0.0.1"
PORT = 8080
URL = f"http://{SERVER}:{PORT}"


def main():
    # enable logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stderr,
    )

    # launch server
    _LOG.info("Serving static server at %s...", URL)
    httpd = ThreadingHTTPServer((SERVER, PORT), partial(SimpleHTTPRequestHandler, directory=GUI_DIR))
    thread = Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    # open in browser
    _LOG.info("Opening server in browser...")
    webbrowser.open(URL)
    thread.join()


if __name__ == "__main__":
    main()
