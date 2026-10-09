import logging
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from .utils import GUI_DIR

_LOG = logging.getLogger(__name__)


def visualize(args):
    server = "127.0.0.1"
    port = 8080
    url = f"http://{server}:{port}"
    httpd = ThreadingHTTPServer((server, port), partial(SimpleHTTPRequestHandler, directory=GUI_DIR))
    # launch server
    _LOG.info("Serving static server at %s...", url)
    thread = Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    # open in browser
    _LOG.info("Opening server in browser...")
    webbrowser.open(url)
    thread.join()
