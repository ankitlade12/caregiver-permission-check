import unittest
from io import BytesIO

from app.server import Application


class HttpBoundaryTests(unittest.TestCase):
    def test_cross_origin_write_never_reaches_store(self):
        app = Application(None)
        response = []
        body = app({
            'REQUEST_METHOD': 'POST', 'PATH_INFO': '/api/reset',
            'HTTP_ORIGIN': 'https://elsewhere.example', 'HTTP_HOST': 'localhost:8080',
            'wsgi.input': BytesIO(b'{}'), 'CONTENT_TYPE': 'application/json',
            'CONTENT_LENGTH': '2',
        }, lambda status, headers: response.append(status))
        self.assertEqual(response, ['403 Forbidden'])
        self.assertIn(b'error', b''.join(body))


class DemoSessionTests(unittest.TestCase):
    def test_demo_edits_persist_while_reset_restores_baseline(self):
        from app.server import working_store
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            path = Path(directory) / "working.rl"
            with working_store(path) as session:
                baseline = session.store.state()
                session.store.availability("maya", False)
                session.store.edit("medicare-claims", "elena", "active", "2026-11-23")
                edited = session.store.state()
            with working_store(path) as session:
                self.assertEqual(session.store.state(), edited)
                outcomes = {task["id"]: task["status"] for task in edited["tasks"]}
                self.assertEqual(outcomes["ssa-payments"], "gap")
                self.assertEqual(outcomes["medicare-claims"], "check")
                session.reset()
                self.assertEqual(session.store.state(), baseline)

    def test_shipped_file_is_protected(self):
        from app.server import BASELINE, working_store

        with self.assertRaises(ValueError), working_store(BASELINE):
            self.fail("The baseline must never be opened for edits.")

    def test_inspect_missing_file_cannot_create_baseline(self):
        from app.server import working_store
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            missing = Path(directory) / "typo.rl"
            with self.assertRaises(FileNotFoundError), working_store(missing, create=False):
                pass
            self.assertFalse(missing.exists())

    def test_second_tab_cannot_reverse_revocation(self):
        from app.server import working_store
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import json

        with TemporaryDirectory() as directory, working_store(Path(directory) / "family.rl") as session:
            app = Application(session)
            base = {"PATH_INFO": "/api/state", "REQUEST_METHOD": "GET", "HTTP_HOST": "localhost"}
            _, state, _ = app.dispatch(base)
            original = dict(id="medicare-claims", person="elena", status="revoked", end="2027-12-31", open_ended=False)
            for update, expected in [(original, 200), (dict(original, status="active", end="2026-12-31"), 412)]:
                body = json.dumps(update).encode()
                status, _, _ = app.dispatch(dict(base, PATH_INFO="/api/record", REQUEST_METHOD="POST",
                    CONTENT_TYPE="application/json", CONTENT_LENGTH=str(len(body)),
                    HTTP_IF_MATCH=state["revision"], **{"wsgi.input": BytesIO(body)}))
                self.assertEqual(status, expected)
            record = next(r for r in session.store.state()["records"] if r["id"] == "medicare-claims")
            self.assertEqual(record["status"], "revoked")

    def test_clearing_an_end_date_needs_explicit_open_ended_confirmation(self):
        from app.server import working_store
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import json

        with TemporaryDirectory() as directory, working_store(Path(directory) / "family.rl") as session:
            app = Application(session)
            base = {"PATH_INFO": "/api/state", "REQUEST_METHOD": "GET", "HTTP_HOST": "localhost"}
            _, state, _ = app.dispatch(base)

            def post(update):
                body = json.dumps(update).encode()
                return app.dispatch(dict(base, PATH_INFO="/api/record", REQUEST_METHOD="POST",
                    CONTENT_TYPE="application/json", CONTENT_LENGTH=str(len(body)),
                    HTTP_IF_MATCH=state["revision"], **{"wsgi.input": BytesIO(body)}))

            update = dict(id="medicare-claims", person="elena", status="active", end=None, open_ended=False)
            self.assertEqual(post(update)[0], 400)
            status, result, _ = post(dict(update, open_ended=True))
            self.assertEqual(status, 200)
            record = next(row for row in result["records"] if row["id"] == "medicare-claims")
            self.assertEqual(record["duration"], "open")


class HttpErrorTests(unittest.TestCase):
    def post(self, session, path, payload):
        import json

        app = Application(session)
        body = json.dumps(payload).encode()
        statuses = []
        result = app({"REQUEST_METHOD": "POST", "PATH_INFO": path, "HTTP_HOST": "localhost",
                      "HTTP_IF_MATCH": app.revision, "CONTENT_TYPE": "application/json",
                      "CONTENT_LENGTH": str(len(body)), "wsgi.input": BytesIO(body)},
                     lambda status, headers: statuses.append(status))
        return statuses[0], json.loads(b"".join(result))

    def test_unexpected_failure_is_a_server_error(self):
        from types import SimpleNamespace

        def broken(identifier, available):
            raise KeyError("a programming error")

        status, body = self.post(SimpleNamespace(store=SimpleNamespace(availability=broken)),
                                 "/api/availability", {"id": "maya", "available": False})
        self.assertEqual(status, "500 Internal Server Error")
        self.assertNotIn("programming error", body["error"])

    def test_wrong_value_type_is_a_bad_request(self):
        from app.server import working_store
        from pathlib import Path
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory, working_store(Path(directory) / "family.rl") as session:
            record = {"id": "medicare-claims", "person": "elena", "status": "active", "end": None, "open_ended": False}
            for path, payload in (("/api/availability", {"id": "maya", "available": "false"}),
                                  ("/api/record", dict(record, end=20271231)),
                                  ("/api/record", dict(record, status=["active"])),
                                  ("/api/record", dict(record, open_ended="false"))):
                with self.subTest(payload=payload):
                    status, body = self.post(session, path, payload)
                    self.assertEqual(status, "400 Bad Request")
                    self.assertTrue(body["error"])


class OutdatedWorkingCopyTests(unittest.TestCase):
    def test_outdated_copy_is_refused_until_reset(self):
        import contextlib
        import io
        import relate
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest import mock
        from app import server
        from app.server import working_store

        def run(*arguments):
            output = io.StringIO()
            with mock.patch("sys.argv", ["app.server", *arguments]), contextlib.redirect_stdout(output), \
                    contextlib.redirect_stderr(output):
                try:
                    server.main()
                except SystemExit as stop:
                    return stop.code, output.getvalue()
            return 0, output.getvalue()

        with TemporaryDirectory() as directory:
            path = Path(directory) / "demo.rl"
            with working_store(path):
                pass
            db = relate.connect(str(path))
            db.execute("MATCH ()-[g:GRANTED_BY]->() DELETE g")
            db.close()
            code, message = run("inspect", "--store", str(path))
            self.assertEqual(code, 1)
            self.assertIn("reset", message)
            self.assertEqual(run("reset", "--store", str(path))[0], 0)
            code, output = run("inspect", "--store", str(path))
            self.assertEqual(code, 0)
            self.assertIn('"tasks"', output)
