import logging
import sys
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

_LOG = logging.getLogger(__name__)
TOP_DIR = Path(__file__).parent.parent.parent.parent
GUI_DIR = TOP_DIR / Path("gui")
GUI_DATA_SYMLINK = GUI_DIR / Path("data")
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

    _LOG.info("NOTE: this command can be easily replaced by 'python -m http.server -d gui'")

    # check data directory (be it symlinked or not) is present
    if not (data_dir := GUI_DATA_SYMLINK).is_dir():
        _LOG.warning("Data path (%s) is not a directory! NOTE: gui will not have any data to work with!", data_dir)

    # launch server
    _LOG.info("Serving static server at %s...", URL)
    thread = None
    try:
        httpd = ThreadingHTTPServer((SERVER, PORT), partial(SimpleHTTPRequestHandler, directory=GUI_DIR))
        thread = Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
    except OSError:
        _LOG.warning("Failed to start server. Probably already running elsewhere. Launching the browser anyway...")

    # open in browser
    _LOG.info("Opening server in browser...")
    webbrowser.open(URL)
    if thread is not None:
        thread.join()


if __name__ == "__main__":
    main()
