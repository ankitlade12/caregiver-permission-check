"""Graph-backed evidence and edits for the fictional family walkthrough."""

import os
import tempfile
from datetime import date
from pathlib import Path

import relate


GRAPH = Path(__file__).resolve().parents[1] / "graph"
COVERAGE = (GRAPH / "queries.cypher").read_text()
NEAR_MISS = (GRAPH / "near_miss.cypher").read_text()


def seed(path):
    """Publish a complete new single-file graph without replacing existing data."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        candidate = Path(directory) / "build.rl"
        db = relate.connect(str(candidate))
        try:
            db.autocommit = False
            statement = []
            for line in (GRAPH / "seed.cypher").read_text().splitlines():
                if not line.strip() or line.lstrip().startswith("//"):
                    continue
                statement.append(line)
                if line.rstrip().endswith(";"):
                    db.execute("\n".join(statement))
                    statement.clear()
            if statement:
                raise ValueError("The final seed statement requires a semicolon.")
            db.commit()
        finally:
            db.close()
        os.link(candidate, path)


DESCRIPTIONS = {
    "valid": "{person} has a current matching record.",
    "subject": "{person} is the person receiving care. A backup must be another named person.",
    "missing": "There is no matching family record.",
    "revoked": "The record naming {person} was revoked.",
    "unavailable": "{person} is unavailable.",
    "future": "The record naming {person} starts on {start}.",
    "outside": "The recorded scope for {person} covers a different matter.",
    "period": "The recorded tax period for {person} differs from the requested period.",
    "ineligible": "The recorded representative qualification for {person} does not cover this task.",
    "ended": "The record naming {person} has ended{end_phrase}.",
    "dates": "The effective dates for {person} need confirmation.",
    "unclear": "The applicability of the record naming {person} needs confirmation.",
    "qualification": "The representative qualification for {person} needs confirmation.",
    "bundle": "The durable authority documentation for {person} needs confirmation.",
    "order": "The preference order for {person} needs confirmation.",
}


FIXES = {
    "agency-appoints": "{agency} appoints this. A family document cannot replace the appointment.",
    "sign-now": "{subject} grants this by signing. {basis} {subject} can still sign.",
    "sign-in-advance": "{subject} signs this ahead of time. {basis} {subject} can still sign,"
                       " so it can be signed now.",
    "signed-before": "{basis} {subject} can no longer sign,"
                     " so only a document {subject} signed earlier counts.",
    "cannot-sign": "{basis} {subject} can no longer sign. Ask {agency} what it accepts instead.",
}


def describe(row):
    ending = row["end_date"]
    return DESCRIPTIONS[row["finding"]].format(**row, end_phrase=f" on {ending}" if ending else "")


def explain(task):
    rows = sorted(task.pop("evidence"), key=lambda row: (row["record"] or "", row["person_id"] or ""))
    if task.pop("conflict"):
        reason = "Multiple VA disclosure forms appear current. Confirm which form VA has on file."
    else:
        status = task["status"]
        reasons = [describe(row) for row in rows if row["record_status"] == status]
        reason = " ".join(dict.fromkeys(reasons))
    task["reason"] = reason
    details = []
    for row in rows:
        if not row["record"]:
            details.append(describe(row))
            continue
        parts = [row["title"], describe(row)]
        if row["matter"]:
            period = f" ({row['period']})" if row["period"] else ""
            parts.append(f"Recorded matter: {row['matter']}{period}.")
        if row["details"]:
            parts.append(row["details"])
        details.append(" ".join(parts))
    task["evidence"] = details
    code, subject = task.pop("fix"), task.pop("subject")
    basis = "In this scenario" if task["kind"] == "scenario" else "Your records show"
    text = FIXES[code].format(agency=task["agency"], subject=subject, basis=basis)
    task["fix"] = {"code": code, "text": text}
    task["near_miss"] = None
    return {(row["record"], row["person_id"]) for row in rows if row["finding"] == "valid"}


class Store:
    def __init__(self, path):
        path = Path(path)
        if not path.is_file():
            raise FileNotFoundError(path)
        self._db = relate.connect(str(path))

    def close(self):
        if not self._db.closed:
            self._db.close()

    def state(self):
        tasks = self._db.execute(COVERAGE).data()
        by_id = {task["id"]: task for task in tasks}
        qualified = {task["id"]: explain(task) for task in tasks}
        for match in self._db.execute(NEAR_MISS).data():
            task = by_id[match["task"]]
            eligible = (match["record"], match["person"]) in qualified[match["related"]]
            if task["status"] == "gap" and eligible:
                task["near_miss"] = f"{match['name']} is a preferred future payee in your records. {match['explanation']}"
                task["near_miss_url"] = match["url"]
        people = self._db.execute("""
            MATCH (p:Person) RETURN p.id AS id,p.name AS name,p.role AS role,
            p.available AS available,p.subject AS subject ORDER BY p.id
        """).data()
        records = self._db.execute("""
            MATCH (r:Record)-[:NAMES]->(p:Person)
            RETURN r.id AS id,r.name AS title,p.id AS person,r.status AS status,
            r.valid_to AS end,r.valid_from AS start,r.duration AS duration ORDER BY r.id,p.id
        """).data()
        return {"day": tasks[0]["day"], "people": people, "records": records, "tasks": tasks}

    def availability(self, identifier, available):
        if type(available) is not bool or not isinstance(identifier, str):
            raise ValueError("Choose a person and a true or false availability.")
        rows = self._db.execute("""
            MATCH (p:Person {id:$id})
            SET p.available=$available RETURN p.id AS id
        """, {"id": identifier, "available": available}).data()
        if not rows:
            raise ValueError("Unknown person.")

    def edit(self, identifier, person, status, end):
        if not all(isinstance(value, str) for value in (identifier, person, status)):
            raise ValueError("Choose a record, named person and status.")
        if status not in {"active", "ended", "revoked"}:
            raise ValueError("Choose an active, ended or revoked record.")
        if end is not None:
            if not isinstance(end, str) or date.fromisoformat(end).isoformat() != end:
                raise ValueError("Choose an end date in YYYY-MM-DD format.")
        params = {"id": identifier, "person": person, "status": status, "end": end}
        rows = self._db.execute("""
            MATCH (r:Record {id:$id})-[:NAMES]->(prior:Person), (p:Person {id:$person})
            WHERE p.subject = false
            MATCH (r)-[:GRANTS]->(a:Authority)
            RETURN r.valid_from AS start,r.duration AS duration, a.id AS authority
        """, params).data()
        if not rows:
            raise ValueError("Choose an existing record and a named caregiver.")
        if len(rows) != 1:
            raise ValueError("This editor handles records with one named recipient.")
        if end and rows[0]["authority"] == "ssa-planning":
            raise ValueError("Advance designations have no time-based end date.")
        if end and rows[0]["start"] and end < rows[0]["start"]:
            raise ValueError("The end date must be on or after the start date.")
        params["duration"] = "dated" if end else ("unknown" if rows[0]["duration"] == "unknown" else "open")
        self._db.execute("""
            MATCH (r:Record {id:$id})-[old:NAMES]->(prior:Person), (p:Person {id:$person})
            DELETE old
            CREATE (r)-[:NAMES]->(p)
            SET r.status=$status,r.valid_to=$end,r.duration=$duration
        """, params)
