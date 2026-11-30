"""The README walkthrough and the shipped store, pinned end to end."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import relate

from app import server
from app.server import BASELINE, Application, working_store
from app.store import seed


# The README's expected results: each task's kind, then its status after
# each walkthrough step (starting records, Maya away, Medicare record ended).
EXPECTED = {
    "ssa-payments": ("current", "covered", "gap", "gap"),
    "ssa-planning": ("planning", "covered", "covered", "covered"),
    "ssa-claim": ("current", "covered", "covered", "covered"),
    "medicare-claims": ("current", "covered", "covered", "check"),
    "va-information": ("current", "covered", "covered", "covered"),
    "va-claim": ("current", "covered", "covered", "covered"),
    "va-payments": ("current", "covered", "gap", "gap"),
    "irs-information": ("current", "covered", "covered", "covered"),
    "irs-capable": ("current", "covered", "covered", "covered"),
    "irs-incapacity": ("scenario", "covered", "covered", "covered"),
}
HEADLINES = ("8 of 8", "6 of 8", "5 of 8")


def snapshot(path):
    """Every node and relationship with its properties, in a stable order."""
    db = relate.connect(str(path))
    try:
        nodes = db.execute("MATCH (n) RETURN labels(n) AS labels, properties(n) AS properties").data()
        links = db.execute("""
            MATCH (a)-[r]->(b)
            RETURN labels(a) AS source, a.id AS source_id, type(r) AS type,
                   properties(r) AS properties, labels(b) AS target, b.id AS target_id
        """).data()
    finally:
        db.close()

    def stable(rows):
        return sorted(json.dumps(row, sort_keys=True) for row in rows)

    return stable(nodes), stable(links)


class ShippedStoreTests(unittest.TestCase):
    def test_shipped_store_matches_a_fresh_seed(self):
        with tempfile.TemporaryDirectory() as directory:
            shipped = Path(directory) / "shipped.rl"
            shutil.copyfile(BASELINE, shipped)
            rebuilt = Path(directory) / "rebuilt.rl"
            seed(rebuilt)
            self.assertEqual(snapshot(shipped), snapshot(rebuilt))


class WalkthroughTests(unittest.TestCase):
    def replay(self, session):
        steps = (
            lambda: None,
            lambda: session.store.availability("maya", False),
            lambda: session.store.edit("medicare-claims", "elena", "active", "2026-11-23"),
        )
        for column, (step, headline) in enumerate(zip(steps, HEADLINES), start=1):
            step()
            state = session.store.state()
            current = [task for task in state["tasks"] if task["kind"] == "current"]
            covered = sum(task["status"] == "covered" for task in current)
            with self.subTest(step=column):
                self.assertEqual(f"{covered} of {len(current)}", headline)
                self.assertEqual(
                    {task["id"]: (task["kind"], task["status"]) for task in state["tasks"]},
                    {task: (row[0], row[column]) for task, row in EXPECTED.items()},
                )

    def test_readme_walkthrough_replays_identically_after_reset(self):
        with tempfile.TemporaryDirectory() as directory, working_store(Path(directory) / "demo.rl") as session:
            self.replay(session)
            session.reset()
            self.replay(session)

    def test_command_line_inspect_matches_the_page(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "demo.rl"
            with working_store(path) as session:
                session.store.availability("maya", False)
                page = Application(session).state()
            output = io.StringIO()
            with mock.patch("sys.argv", ["app.server", "inspect", "--store", str(path)]), \
                    contextlib.redirect_stdout(output):
                server.main()
            page.pop("revision")
            self.assertEqual(json.loads(output.getvalue()), page)
