"""Serveur local de la démo (bibliothèque standard uniquement).

Lancer depuis la racine du dépôt :  python demo/server.py
"""

import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

DEMO_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DEMO_DIR.parent))  # pour importer src/ et experiments/

from demo import engine  # noqa: E402

# Types fixés à la main : sous Windows, la détection automatique peut se tromper.
FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # pas de journal dans le terminal pendant la présentation

    def send(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, data, status=200):
        self.send(status, json.dumps(data).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in FILES:
            name, content_type = FILES[url.path]
            self.send(200, (DEMO_DIR / "static" / name).read_bytes(), content_type)
        elif url.path == "/api/instance":
            query = {key: values[0] for key, values in parse_qs(url.query).items()}
            self.answer(lambda: engine.instance(
                query.get("name", "ref4"),
                int(query.get("exams", 12)),
                int(query.get("groups", 6)),
                int(query.get("seed", 15)),
            ))
        else:
            self.send_json({"error": "Page introuvable."}, 404)

    def do_POST(self):
        def handle():
            # Exiger du JSON empêche un autre site ouvert dans le navigateur d'appeler la démo.
            if self.headers.get("Content-Type") != "application/json":
                raise ValueError("Requête refusée.")
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(min(length, 1_000_000)))
            problem = engine.make_problem(data["problem"])
            if self.path == "/api/analyze":
                return engine.analyze(problem, data["timetable"])
            if self.path == "/api/solve":
                return engine.solve(problem)
            if self.path == "/api/greedy":
                return engine.greedy_steps(problem, bool(data.get("penalty", True)))
            if self.path == "/api/backtracking":
                return engine.backtracking_steps(problem)
            if self.path == "/api/annealing":
                return engine.annealing_steps(problem, int(data.get("seed", 0)))
            raise ValueError("Requête inconnue.")

        self.answer(handle)

    def answer(self, compute):
        try:
            self.send_json(compute())
        except (ValueError, KeyError, TypeError, RuntimeError) as error:
            self.send_json({"error": str(error)}, 400)


def main():
    for port in range(8000, 8010):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        raise SystemExit("Aucun port libre entre 8000 et 8009.")

    address = f"http://127.0.0.1:{port}"
    print(f"Demo disponible sur {address}  (Ctrl+C pour arreter)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Arret.")


if __name__ == "__main__":
    main()
