"""Coverage answers and record edits for the fictional family, read from and written to the graph."""

import os
import tempfile
from datetime import date
from pathlib import Path

import relate


GRAPH = Path(__file__).resolve().parents[1] / "graph"
COVERAGE = (GRAPH / "queries.cypher").read_text()
NEAR_MISS = (GRAPH / "near_miss.cypher").read_text()


SHAPE_CHECKS = (
    """MATCH (a:Authority)
       OPTIONAL MATCH (a)-[g:GRANTED_BY]->()
       WITH a, count(g) AS grants, count(g.in_advance) AS timings
       OPTIONAL MATCH (a)-[c:CITES {primary: true}]->(:Source)
       WITH a, grants, timings, count(c) AS primaries
       WHERE a.checks IS NULL OR a.time_limited IS NULL OR grants <> 1 OR timings <> 1 OR primaries <> 1
          OR any(check IN a.checks WHERE NOT check IN ['qualification', 'bundle', 'one-on-file'])
          OR ('one-on-file' IN a.checks AND a.conflict_note IS NULL)
       RETURN a.id AS id ORDER BY id""",
    """MATCH (t:Task)
       OPTIONAL MATCH (t)-[n:REQUIRES]->(:Authority)
       WITH t, count(n) AS needs
       OPTIONAL MATCH (t)-[w:AT]->(:Agency)
       WITH t, needs, count(w) AS places
       WHERE needs <> 1 OR places <> 1
       RETURN t.id AS id ORDER BY id""",
    """MATCH (p:Person {subject: true})
       WITH count(p) AS subjects, collect(p.capacity) AS capacities
       WHERE subjects <> 1 OR size(capacities) <> 1
       RETURN 'the subject and their recorded capacity' AS id""",
)


def incomplete(db):
    """What lacks the structure the queries rely on; empty when the graph is complete."""
    return [row["id"] for query in SHAPE_CHECKS for row in db.execute(query).data()]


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
            missing = incomplete(db)
            if missing:
                raise ValueError("The seed leaves rule data missing for: " + ", ".join(missing))
            db.commit()
        finally:
            db.close()
        os.link(candidate, path)


DESCRIPTIONS = {
    "valid": "{person}'s {title} covers this{through}.",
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


WHO_CAN_GRANT = {  # the sentence for the Why? path, and the short tag for the row
    "agency-appoints": {"text": "{agency} appoints this. A family document cannot replace the appointment.",
                        "tag": "Only {agency} can appoint"},
    "sign-now": {"text": "{subject} grants this by signing. {basis} {subject} can still sign.",
                 "tag": "{hedge}{subject} can sign now"},
    "sign-in-advance": {"text": "{subject} signs this ahead of time. {basis} {subject} can still sign,"
                                " so it can be signed now.",
                        "tag": "{hedge}{subject} can sign this now"},
    "signed-before": {"text": "{basis} {subject} can no longer sign,"
                              " so this route needs a document {subject} signed earlier.",
                      "tag": "Needs a document signed earlier"},
    "cannot-sign": {"text": "{basis} {subject} can no longer sign. Ask {agency} what it accepts instead.",
                    "tag": "{hedge}{subject} can no longer sign"},
}


def scenario_note(subject):
    """The subject's recorded capacity, stated once, so a scenario reads as the other case."""
    name = subject["name"]
    if subject["capacity"] == "capable":
        return (f"Your records show {name} can sign. The scenario below shows what would apply"
                f" if {name} could no longer sign.")
    return (f"Your records show {name} can no longer sign. The scenario below shows what would"
            f" apply if {name} still could.")


def long_date(iso):
    day = date.fromisoformat(iso)
    return f"{day:%B} {day.day}, {day.year}"


def describe(row):
    start, ending = row["start"], row["end_date"]
    title = row["title"]
    if title and title[1:2].islower():  # a common noun mid-sentence; acronyms such as SSA keep their case
        title = title[0].lower() + title[1:]
    return DESCRIPTIONS[row["finding"]].format(
        **dict(row, title=title, start=long_date(start) if start else start),
        end_phrase=f" on {long_date(ending)}" if ending else "",
        through=f" through {long_date(ending)}" if ending else "")


def present_finding(row):
    """One record on the Why? path: what it is, whom it names, and whether it covers the task."""
    matter = row["matter"]
    if matter and row["period"]:
        matter += f" ({row['period']})"
    return {"record": row["record"], "title": row["title"], "person": row["person"],
            "status": row["record_status"], "text": describe(row), "matter": matter,
            "details": row["details"], "start": row["start"], "end": row["end_date"],
            "duration": row["duration"]}


def present(row):
    """A coverage row as the page shows it, and the (record, person) pairs that qualify for it."""
    task = dict(row)
    rows = sorted(task.pop("findings"), key=lambda row: (row["record"] or "", row["person_id"] or ""))
    note = task.pop("conflict_note")
    if task.pop("conflict"):
        reason = note
    else:
        status = task["status"]
        reasons = [describe(row) for row in rows if row["record_status"] == status]
        reason = " ".join(dict.fromkeys(reasons))
    task["reason"] = reason
    task["findings"] = [present_finding(row) for row in rows]
    code, subject = task.pop("who_can_grant"), task.pop("subject")
    scenario = task["kind"] == "scenario"
    words = {"agency": task["agency"], "subject": subject,
             "basis": "In this scenario" if scenario else "Your records show",
             "hedge": "In this scenario, " if scenario else ""}
    task["who_can_grant"] = {"code": code, **{part: template.format(**words)
                                              for part, template in WHO_CAN_GRANT[code].items()}}
    task["near_miss"] = None
    return task, {(row["record"], row["person_id"]) for row in rows if row["finding"] == "valid"}


def near_misses(statuses, qualified, matches):
    """For each gap, every eligible holder of a commonly confused record, in query order."""
    by_task = {}
    for match in matches:
        eligible = (match["record"], match["person"]) in qualified[match["related"]]
        if statuses[match["task"]] == "gap" and eligible:
            by_task.setdefault(match["task"], []).append(match)
    return {task: near_miss(found) for task, found in by_task.items()}


def near_miss(matches):
    """One task's near-miss: a sentence naming every holder, then their records and the source."""
    names = list(dict.fromkeys(match["name"] for match in matches))
    first = matches[0]
    people = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    role = "is " + first["holder_one"] if len(names) == 1 else "are " + first["holder_many"]
    return {"text": f"{people} {role} in your records. {first['explanation']}",
            "records": [{"title": match["record_title"], "person": match["name"]} for match in matches],
            "source": {"title": first["source"], "url": first["url"]}}


def duration_after_edit(record, end, open_ended):
    """The record's duration once an edit sets this end date, or why the edit cannot be saved."""
    if end and open_ended:
        raise ValueError("Enter an end date or confirm the record has none, not both.")
    if end and not record["time_limited"]:
        raise ValueError("This kind of record has no time-based end date.")
    if end and record["start"] and end < record["start"]:
        raise ValueError("The end date must be on or after the start date.")
    if end:
        return "dated"
    if open_ended:
        return "open"
    if record["duration"] == "dated":
        raise ValueError("Enter the end date, or confirm the record grants permission with no end date.")
    return record["duration"]


class Store:
    def __init__(self, path):
        path = Path(path)
        if not path.is_file():
            raise FileNotFoundError(path)
        self._db = relate.connect(str(path))
        missing = incomplete(self._db)
        if missing:
            self._db.close()
            raise ValueError(f"The graph at {path} does not match the current demo. Missing rule data for: "
                             f"{', '.join(missing)}. Run `.venv/bin/python -m app.server reset` to replace "
                             "it with the shipped records.")

    def close(self):
        if not self._db.closed:
            self._db.close()

    def state(self):
        presented = [present(row) for row in self._db.execute(COVERAGE).data()]
        tasks = [task for task, _ in presented]
        by_id = {task["id"]: task for task in tasks}
        qualified = {task["id"]: pairs for task, pairs in presented}
        statuses = {task["id"]: task["status"] for task in tasks}
        for identifier, miss in near_misses(statuses, qualified, self._db.execute(NEAR_MISS).data()).items():
            by_id[identifier]["near_miss"] = miss
        people = self._db.execute("""
            MATCH (p:Person) RETURN p.id AS id,p.name AS name,p.role AS role,
            p.available AS available,p.subject AS subject,p.capacity AS capacity ORDER BY p.id
        """).data()
        records = self._db.execute("""
            MATCH (r:Record)-[:NAMES]->(p:Person), (r)-[:GRANTS]->(a:Authority)-[:ISSUED_BY]->(ag:Agency),
                  (t:Task)-[:REQUIRES]->(a)
            RETURN r.id AS id,r.name AS title,p.id AS person,r.status AS status,
            r.valid_to AS end,r.valid_from AS start,r.duration AS duration,
            a.time_limited AS time_limited, ag.name AS agency ORDER BY t.position,r.id,p.id
        """).data()
        subject = next(person for person in people if person["subject"])
        return {"day": tasks[0]["day"], "people": people, "records": records, "tasks": tasks,
                "scenario_note": scenario_note(subject)}

    def availability(self, identifier, available):
        if type(available) is not bool or not isinstance(identifier, str):
            raise ValueError("Choose a person and a true or false availability.")
        rows = self._db.execute("""
            MATCH (p:Person {id:$id})
            SET p.available=$available RETURN p.id AS id
        """, {"id": identifier, "available": available}).data()
        if not rows:
            raise ValueError("Unknown person.")

    def edit(self, identifier, person, status, end, open_ended=False):
        if not all(isinstance(value, str) for value in (identifier, person, status)):
            raise ValueError("Choose a record, named person and status.")
        if type(open_ended) is not bool:
            raise ValueError("Say whether the record has no end date with true or false.")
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
            RETURN r.valid_from AS start,r.duration AS duration, a.time_limited AS time_limited
        """, params).data()
        if not rows:
            raise ValueError("Choose an existing record and a named caregiver.")
        if len(rows) != 1:
            raise ValueError("This editor handles records that name one person.")
        params["duration"] = duration_after_edit(rows[0], end, open_ended)
        self._db.execute("""
            MATCH (r:Record {id:$id})-[old:NAMES]->(prior:Person), (p:Person {id:$person})
            DELETE old
            CREATE (r)-[:NAMES]->(p)
            SET r.status=$status,r.valid_to=$end,r.duration=$duration
        """, params)
