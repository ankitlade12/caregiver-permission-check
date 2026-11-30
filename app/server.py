"""Local HTTP interface and command line for the fictional family graph."""

import argparse
from contextlib import contextmanager
from http import HTTPStatus
import json
import mimetypes
import os
from pathlib import Path
import shutil
import tempfile
from uuid import uuid4
from wsgiref.simple_server import make_server

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data/family.rl"
WORKING = ROOT / ".demo/family.rl"
STATIC = ROOT / "app/static"


def copy_baseline(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as copy:
        temporary = Path(copy.name)
    try:
        shutil.copyfile(BASELINE, temporary)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def working_store(path, *, create=True):
    """Keep a single owner while the app is serving or resetting this copy."""
    from app.store import Store
    import fcntl

    path = path.resolve()
    if path == BASELINE.resolve() or (path.exists() and path.samefile(BASELINE)):
        raise ValueError("Choose a working file separate from the distributed baseline.")
    if not create and not path.is_file():
        raise FileNotFoundError(f"No working graph at {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(path.suffix + ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("Close the running app before reopening this working file.") from error
        if not path.exists():
            copy_baseline(path)
        session = Session(path, Store(path))
        try:
            yield session
        finally:
            session.store.close()


class Session:
    def __init__(self, path, store):
        self.path = path
        self.store = store

    def reset(self):
        from app.store import Store
        self.store.close()
        try:
            copy_baseline(self.path)
        finally:
            self.store = Store(self.path)


class Application:
    def __init__(self, session):
        self.session = session
        self.revision = f'"{uuid4().hex}"'

    def state(self):
        return {**self.session.store.state(), "revision": self.revision}

    def __call__(self, env, start_response):
        status, data, media = self.dispatch(env)
        if media == "application/json":
            data = json.dumps(data, ensure_ascii=False).encode()
        start_response(f"{status} {HTTPStatus(status).phrase}", [
            ("Content-Type", media), ("Content-Length", str(len(data))),
            ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
        ])
        return [data]

    def dispatch(self, env):
        path = env["PATH_INFO"]
        method = env["REQUEST_METHOD"]
        host = env.get("HTTP_HOST", "").split(":")[0]
        if host not in {"localhost", "127.0.0.1"}:
            return 403, {"error": "Use the local app address."}, "application/json"
        if method == "GET" and path == "/api/state":
            return 200, self.state(), "application/json"
        if method == "GET":
            filename = "index.html" if path == "/" else path[1:]
            filename = filename.removeprefix("static/")
            file = STATIC / filename
            if filename == Path(filename).name and file.is_file():
                return 200, file.read_bytes(), mimetypes.guess_type(filename)[0] or "application/octet-stream"
        if method == "POST" and path in {"/api/availability", "/api/record", "/api/reset"}:
            origin = env.get("HTTP_ORIGIN")
            if origin and origin != "http://" + env["HTTP_HOST"]:
                return 403, {"error": "Open the editor in the local app."}, "application/json"
            if env.get("HTTP_IF_MATCH") != self.revision:
                return 412, {"error": "The family records changed in another tab."}, "application/json"
            try:
                self.mutate(path, env)
            except (ValueError, KeyError) as error:
                return 400, {"error": str(error)}, "application/json"
            self.revision = f'"{uuid4().hex}"'
            return 200, self.state(), "application/json"
        return 404, {"error": "Page or action not found."}, "application/json"

    def mutate(self, path, env):
        length = int(env.get("CONTENT_LENGTH") or 0)
        if not 0 < length <= 4096 or env.get("CONTENT_TYPE", "").split(";")[0] != "application/json":
            raise ValueError("Send a small JSON object.")
        body = json.loads(env["wsgi.input"].read(length))
        fields = {
            "/api/availability": {"id", "available"},
            "/api/record": {"id", "person", "status", "end"},
            "/api/reset": set(),
        }[path]
        if not isinstance(body, dict) or body.keys() != fields:
            raise ValueError("The submitted fields do not match this action.")
        for field in fields - {"available", "end"}:
            if not isinstance(body[field], str):
                raise ValueError(f"Invalid {field}.")
        if path == "/api/availability":
            if type(body["available"]) is not bool:
                raise ValueError("Availability must be true or false.")
            self.session.store.availability(body["id"], body["available"])
        elif path == "/api/record":
            if body["end"] is not None and not isinstance(body["end"], str):
                raise ValueError("Choose a date or leave the end date blank.")
            self.session.store.edit(body["id"], body["person"], body["status"], body["end"])
        else:
            self.session.reset()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["serve", "inspect", "seed"], nargs="?", default="serve")
    parser.add_argument("--store", type=Path, default=WORKING)
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    if args.action == "seed":
        from app.store import seed
        if args.store.exists():
            parser.error("Choose a new path for the rebuilt store.")
        args.store.parent.mkdir(parents=True, exist_ok=True)
        seed(args.store)
        return
    try:
        with working_store(args.store, create=args.action == "serve") as session:
            if args.action == "inspect":
                print(json.dumps(session.store.state(), indent=2, ensure_ascii=False))
            else:
                with make_server("127.0.0.1", args.port, Application(session)) as server:
                    print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
                    server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
