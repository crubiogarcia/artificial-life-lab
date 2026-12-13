import json
import threading

from pathlib import Path
from http.server import BaseHTTPRequestHandler
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from main import list_worlds
from engine.simulation_manager import SimulationManager


VIEWER_DIR = Path(__file__).resolve().parent / "viewer"
WORLDS_DIR = Path(__file__).resolve().parent / "worlds"

class Server:

    def __init__(self, manager, port=8000):
        self.manager = manager
        self.port = port

    def get_state(self, name=None):

        with self.manager.lock:

            if name is None:
                return None

            simulation = self.manager.get(name)
            world = simulation.world

            return {
                "name": name,
                "dimensions": world.dimensions,
                "tick": world.tick,
                "paused": simulation.paused,
                "properties": world.properties,
                "entities": [
                    vars(entity)
                    for entity in world.entities
                ]
            }

    def run(self):

        server = self

        class Handler(BaseHTTPRequestHandler):

            def send_content(self, body, content_type, status=200):

                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def send_json(self, data, status=200):

                body = json.dumps(data).encode("utf-8")

                self.send_content(
                    body,
                    "application/json; charset=utf-8",
                    status
                )

            def send_file(self, filename, content_type):

                filepath = VIEWER_DIR / filename

                if not filepath.is_file():
                    self.send_json(
                        {"error": "File not found"},
                        status=404
                    )
                    return

                self.send_content(
                    filepath.read_bytes(),
                    content_type
                )

            def send_world_visuals(
                self, world_name, filename="visuals.js"
            ):

                if world_name not in list_worlds():

                    self.send_json(
                        {"error": "World not found"},
                        status=404
                    )
                    return

                filepath = (
                    WORLDS_DIR / world_name / filename
                ).resolve()

                if (
                    not filepath.is_relative_to(
                        WORLDS_DIR.resolve()
                    )
                    or not filepath.is_file()
                ):

                    self.send_json(
                        {"error": "Visuals not found"},
                        status=404
                    )
                    return

                self.send_content(
                    filepath.read_bytes(),
                    "text/javascript; charset=utf-8"
                )


            def send_history(self, world_name, limit):

                if world_name not in list_worlds():

                    self.send_json(
                        {"error": "World not found"},
                        status=404
                    )
                    return

                data_dir = (
                    WORLDS_DIR.parent / "data"
                ).resolve()

                filepath = (
                    data_dir
                    / f"{world_name}_history.jsonl"
                ).resolve()

                if not filepath.is_relative_to(data_dir):

                    self.send_json(
                        {"error": "Invalid history path"},
                        status=404
                    )
                    return

                records = []

                if filepath.is_file():

                    # Read at most the final 2 MB

                    with filepath.open("rb") as file:

                        file.seek(0, 2)
                        size = file.tell()

                        start = max(
                            0, size - 2 * 1024 * 1024
                        )

                        file.seek(start)

                        if start:
                            file.readline()

                        lines = file.read().splitlines()

                    for line in lines[-limit:]:

                        try:
                            records.append(json.loads(line))
                        except (ValueError, UnicodeError):
                            continue

                # Deduplicate ticks after restart

                unique = {
                    r["tick"]: r
                    for r in records
                    if "tick" in r
                }

                records = [
                    unique[tick]
                    for tick in sorted(unique)
                ]

                self.send_json({
                    "world": world_name,
                    "records": records
                })


            def do_GET(self):

                url = urlsplit(self.path)
                path = url.path
                params = parse_qs(url.query)

                files = {
                    "/": ("index.html", "text/html"),
                    "/history": ("history.html", "text/html"),
                    "/history.js": ("history.js", "text/javascript"),
                    "/style.css": ("style.css", "text/css"),
                    "/renderer.js": ("renderer.js", "text/javascript"),
                    "/app.js": ("app.js", "text/javascript"),
                    "/statistics.js": (
                        "statistics.js", "text/javascript"
                    )
                }

                if path in files:

                    filename, content_type = files[path]

                    self.send_file(
                        filename,
                        content_type + "; charset=utf-8"
                    )

                elif path in (
                    "/api/visuals",
                    "/api/statistics",
                    "/api/charts"
                ):

                    world_name = params.get(
                        "world", [None]
                    )[0]

                    filename = {
                        "/api/visuals": "visuals.js",
                        "/api/statistics": "statistics.js",
                        "/api/charts": "charts.js"
                    }[path]

                    self.send_world_visuals(
                        world_name, filename
                    )

                elif path == "/api/history":

                    world_name = params.get(
                        "world", [None]
                    )[0]

                    try:
                        limit = int(
                            params.get("limit", ["288"])[0]
                        )
                    except ValueError:
                        limit = 288

                    limit = max(1, min(288, limit))

                    self.send_history(world_name, limit)

                elif path == "/api/status":

                    names = server.manager.list()

                    self.send_json({
                        "application": "Artificial Life Lab",
                        "status": "running",
                        "simulation_active": bool(names),
                        "simulation_count": len(names)
                    })

                elif path == "/api/worlds":

                    self.send_json({
                        "worlds": list_worlds()
                    })

                elif path == "/api/simulations":

                    self.send_json({
                        "simulations": server.manager.list()
                    })

                elif path == "/api/state":

                    name = params.get("name", [None])[0]

                    with server.manager.lock:

                        try:
                            body = json.dumps({
                                "world": server.get_state(name)
                            }).encode("utf-8")

                        except KeyError:
                            body = None

                    if body is None:
                        self.send_json(
                            {"error": "Simulation not found"},
                            status=404
                        )
                    else:
                        self.send_content(
                            body,
                            "application/json; charset=utf-8"
                        )

                else:

                    self.send_json(
                        {"error": "Not found"},
                        status=404
                    )

        httpd = ThreadingHTTPServer(
            ("0.0.0.0", self.port),
            Handler
        )

        print(f"Server running on port {self.port}")

        try:
            httpd.serve_forever()

        finally:
            httpd.server_close()


if __name__ == "__main__":

    manager = SimulationManager()

    scheduler = threading.Thread(
        target=manager.run,
        daemon=True
    )

    scheduler.start()

    try:
        Server(manager).run()

    except KeyboardInterrupt:
        pass

    finally:
        manager.stop()
        scheduler.join()
