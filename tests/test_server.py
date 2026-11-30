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
            original = dict(id="medicare-claims", person="elena", status="revoked", end=None)
            for update, expected in [(original, 200), (dict(original, status="active", end="2026-12-31"), 412)]:
                body = json.dumps(update).encode()
                status, _, _ = app.dispatch(dict(base, PATH_INFO="/api/record", REQUEST_METHOD="POST",
                    CONTENT_TYPE="application/json", CONTENT_LENGTH=str(len(body)),
                    HTTP_IF_MATCH=state["revision"], **{"wsgi.input": BytesIO(body)}))
                self.assertEqual(status, expected)
            record = next(r for r in session.store.state()["records"] if r["id"] == "medicare-claims")
            self.assertEqual(record["status"], "revoked")
