"""Local static preview mounted at the production base path."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import tempfile
from validate_m1_inputs import ROOT

with tempfile.TemporaryDirectory(prefix='m1-preview-') as directory:
    (Path(directory)/'arXiv-report').symlink_to(ROOT/'_build/html',target_is_directory=True)
    print('http://localhost:8000/arXiv-report/',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8000),partial(SimpleHTTPRequestHandler,directory=directory)).serve_forever()
