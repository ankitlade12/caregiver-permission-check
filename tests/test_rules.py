import tempfile
import unittest
from pathlib import Path

import relate

from app.store import Store, seed


class RuleTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "family.rl"
        seed(self.path)
        self.store = Store(self.path)
        self.addCleanup(self.store.close)

    def task(self, identifier):
        return next(row for row in self.store.state()["tasks"] if row["id"] == identifier)

    def test_ssa_payments_need_appointment(self):
        self.assertEqual(self.task("ssa-payments")["status"], "covered")
        self.store.availability("maya", False)
        task = self.task("ssa-payments")
        self.assertEqual(task["status"], "gap")
        self.assertIn("Elena", task["near_miss"]["text"])
        self.assertIn("Maya", task["reason"])

    def test_agency_appointment_gap_says_only_the_agency_can_appoint(self):
        self.store.availability("maya", False)
        for identifier, agency in (("ssa-payments", "Social Security"), ("va-payments", "VA")):
            with self.subTest(task=identifier):
                task = self.task(identifier)
                self.assertEqual(task["status"], "gap")
                self.assertEqual(task["who_can_grant"]["code"], "agency-appoints")
                self.assertIn(agency, task["who_can_grant"]["text"])
                self.assertIn("cannot replace", task["who_can_grant"]["text"])

    def test_signed_authorization_gap_says_frank_can_still_sign(self):
        self.store.availability("elena", False)
        task = self.task("medicare-claims")
        self.assertEqual(task["status"], "gap")
        self.assertEqual(task["who_can_grant"]["code"], "sign-now")
        self.assertIn("Frank", task["who_can_grant"]["text"])
        self.assertIn("can still sign", task["who_can_grant"]["text"])

    def test_advance_documents_depend_on_when_frank_can_sign(self):
        self.store.edit("ssa-planning", "elena", "revoked", None)
        planning = self.task("ssa-planning")
        self.assertEqual(planning["status"], "gap")
        self.assertEqual(planning["who_can_grant"]["code"], "sign-in-advance")
        self.assertIn("can still sign", planning["who_can_grant"]["text"])
        self.change("irs-incapacity", "status", "revoked")
        scenario = self.task("irs-incapacity")
        self.assertEqual(scenario["status"], "gap")
        self.assertEqual(scenario["who_can_grant"]["code"], "signed-before")
        self.assertIn("signed earlier", scenario["who_can_grant"]["text"])
        self.assertNotIn("only", scenario["who_can_grant"]["text"])

    def test_recorded_capacity_decides_which_tasks_are_current(self):
        self.store._db.execute("MATCH (p:Person {subject: true}) SET p.capacity = 'incapacity'")
        tasks = {task["id"]: task for task in self.store.state()["tasks"]}
        self.assertEqual(tasks["irs-capable"]["kind"], "scenario")
        self.assertEqual(tasks["irs-incapacity"]["kind"], "current")
        self.assertEqual(tasks["ssa-planning"]["kind"], "planning")
        self.assertEqual(tasks["medicare-claims"]["who_can_grant"]["code"], "cannot-sign")
        self.assertIn("Your records show Frank can no longer sign", tasks["medicare-claims"]["who_can_grant"]["text"])
        self.assertIn("In this scenario Frank can still sign", tasks["irs-capable"]["who_can_grant"]["text"])

    def test_ssa_preference_is_planning(self):
        self.assertEqual(self.task("ssa-planning")["kind"], "planning")
        self.store.edit("ssa-planning", "elena", "revoked", None)
        self.store.availability("maya", False)
        self.assertEqual(self.task("ssa-planning")["status"], "gap")
        self.assertFalse(self.task("ssa-payments")["near_miss"])

    def test_ssa_claim_requires_qualified_named_representative(self):
        original = self.record("ssa-claim")
        other = "elena" if original["person"] == "maya" else "maya"
        self.store.edit("ssa-claim", other, "active", original["end"])
        self.assertEqual(self.task("ssa-claim")["status"], "check")

    def record(self, identifier):
        return next(row for row in self.store.state()["records"] if row["id"] == identifier)

    def test_medicare_end_is_inclusive(self):
        self.store.availability("maya", False)
        self.store.edit("medicare-claims", "elena", "active", "2026-11-30")
        self.assertEqual(self.task("medicare-claims")["status"], "covered")
        self.store.edit("medicare-claims", "elena", "active", "2026-11-29")
        task = self.task("medicare-claims")
        self.assertEqual(task["status"], "check")
        self.assertIn("ended on November 29, 2026", task["reason"])
        self.assertEqual(self.task("ssa-payments")["status"], "gap")

    def test_va_disclosure_holder_gains_no_representation_or_payments(self):
        self.store.edit("va-information", "maya", "active", None)
        self.store.availability("elena", False)
        self.assertEqual(self.task("va-information")["status"], "covered")
        self.assertEqual(self.task("va-claim")["status"], "gap")
        self.change("va-payments", "status", "revoked")
        self.assertEqual(self.task("va-payments")["status"], "gap")
        self.store.availability("maya", False)
        self.assertEqual(self.task("va-information")["status"], "gap")

    def test_medicare_authorization_follows_its_named_holder(self):
        self.store.edit("medicare-claims", "maya", "active", "2027-12-31")
        self.store.availability("elena", False)
        task = self.task("medicare-claims")
        self.assertEqual(task["status"], "covered")
        self.assertIn("Maya", task["reason"])
        self.store.availability("maya", False)
        self.assertEqual(self.task("medicare-claims")["status"], "gap")

    def test_va_claim_requires_qualified_representative(self):
        self.change("va-claim", "qualification", "unknown")
        self.assertEqual(self.task("va-claim")["status"], "check")

    def test_va_payments_need_fiduciary_appointment(self):
        self.change("va-payments", "status", "revoked")
        self.assertEqual(self.task("va-payments")["status"], "gap")
        self.assertFalse(self.task("va-payments")["near_miss"])

    def test_irs_information_must_match_matter(self):
        self.change("irs-information", "matter", "unrelated")
        self.assertEqual(self.task("irs-information")["status"], "gap")

    def test_irs_representation_must_match_period(self):
        self.change("irs-capable", "period", "2024")
        self.assertEqual(self.task("irs-capable")["status"], "gap")

    def test_irs_incapacity_requires_document_bundle(self):
        self.assertEqual(self.task("irs-incapacity")["kind"], "scenario")
        self.change("irs-incapacity", "bundle", "incomplete")
        self.assertEqual(self.task("irs-incapacity")["status"], "check")

    def change(self, identifier, field, value):
        self.store._db.execute(
            "MATCH (r:Record {id:$id}) SET r." + field + " = $value",
            {"id": identifier, "value": value},
        )

    def test_start_duration_and_scope(self):
        self.change("medicare-claims", "valid_from", "2026-12-01")
        self.assertEqual(self.task("medicare-claims")["status"], "gap")
        self.change("medicare-claims", "valid_from", "2026-11-30")
        self.assertEqual(self.task("medicare-claims")["status"], "covered")
        self.change("medicare-claims", "duration", "unknown")
        self.assertEqual(self.task("medicare-claims")["status"], "check")
        self.change("medicare-claims", "scope", "outside")
        self.assertEqual(self.task("medicare-claims")["status"], "gap")

    def test_reject_partial_edit_and_invalid_date(self):
        before = self.record("medicare-claims")
        for person, status, end in [
            ("missing", "active", None), ("elena", "invalid", None),
            ("maya", "active", "2026-02-31"), ("maya", "active", "1900-01-01"),
        ]:
            with self.assertRaises(ValueError):
                self.store.edit("medicare-claims", person, status, end)
            self.assertEqual(before, self.record("medicare-claims"))

    def test_an_end_date_cannot_also_be_confirmed_open_ended(self):
        before = self.record("medicare-claims")
        with self.assertRaises(ValueError):
            self.store.edit("medicare-claims", "elena", "active", "2027-01-01", open_ended=True)
        self.assertEqual(before, self.record("medicare-claims"))

    def test_every_task_has_findings_and_sources(self):
        state = self.store.state()
        self.assertEqual(state["day"], "2026-11-30")
        self.assertEqual(len(state["tasks"]), 10)
        for task in state["tasks"]:
            with self.subTest(task=task["id"]):
                self.assertEqual(task["status"], "covered")
                self.assertTrue(task["next_step"])
                self.assertTrue(task["findings"])
                self.assertTrue(task["sources"])
                self.assertTrue(all(source["url"].startswith("https://") for source in task["sources"]))

    def test_edits_persist_and_seed_refuses_an_existing_store(self):
        self.store.availability("maya", False)
        self.store.close()
        self.store = Store(self.path)
        self.addCleanup(self.store.close)
        self.assertEqual(self.task("ssa-payments")["status"], "gap")
        with self.assertRaises(FileExistsError):
            seed(self.path)
        self.assertEqual(self.task("ssa-payments")["status"], "gap")

    def test_first_preference_and_holder_validation(self):
        self.change("ssa-planning", "designation_order", 2)
        self.assertNotEqual(self.task("ssa-planning")["status"], "covered")
        with self.assertRaises(ValueError):
            self.store.edit("medicare-claims", "frank", "active", None)
        with self.assertRaises(ValueError):
            self.store.availability("maya", "false")
        with self.assertRaises(ValueError):
            self.store.availability("unknown", True)

    def additional_record(self, identifier, holder="maya"):
        self.store._db.execute("""
            MATCH (r:Record {id:$id})-[:GRANTS]->(a), (p:Person {id:$holder})
            CREATE (extra:Record)-[:GRANTS]->(a), (extra)-[:NAMES]->(p)
            SET extra = properties(r), extra.id = 'second'
        """, {"id": identifier, "holder": holder})

    def test_independent_expired_record_cannot_cancel_coverage(self):
        self.additional_record("medicare-claims")
        self.change("second", "valid_to", "2026-11-29")
        task = self.task("medicare-claims")
        self.assertEqual(task["status"], "covered")
        self.assertIn("Elena", task["reason"])
        self.assertNotIn("Maya", task["reason"])
        self.assertEqual(len(task["findings"]), 2)

    def test_disclosure_conflict_requires_va_confirmation(self):
        self.additional_record("va-information")
        self.store.availability("maya", False)
        self.assertEqual(self.task("va-information")["status"], "check")
        self.change("second", "status", "revoked")
        self.assertEqual(self.task("va-information")["status"], "covered")

    def test_another_named_holder_remains_eligible(self):
        self.store._db.execute("""
            MATCH (r:Record {id:'medicare-claims'}),(p:Person {id:'maya'})
            CREATE (r)-[:NAMES]->(p)
        """)
        self.store.availability("elena", False)
        task = self.task("medicare-claims")
        self.assertEqual(task["status"], "covered")
        self.assertIn("Maya", task["reason"])

    def test_no_matching_record_preserves_task_and_source(self):
        self.store._db.execute("MATCH (r:Record {id:'ssa-payments'}) DETACH DELETE r")
        task = self.task("ssa-payments")
        self.assertEqual(task["status"], "gap")
        self.assertTrue(task["sources"])
        self.assertIn("Elena", task["near_miss"]["text"])

    def test_near_miss_names_every_eligible_holder_in_order(self):
        self.change("ssa-payments", "status", "revoked")
        self.additional_record("ssa-planning")
        task = self.task("ssa-payments")
        self.assertEqual(task["status"], "gap")
        self.assertTrue(task["near_miss"]["text"].startswith(
            "Elena and Maya are preferred future payees in your records."))
        self.assertEqual(task["near_miss"]["source"]["url"],
                         "https://secure.ssa.gov/apps10/poms.nsf/lnx/0200502085")

    def test_near_miss_names_each_holder_once_and_lists_every_record(self):
        self.change("ssa-payments", "status", "revoked")
        self.additional_record("ssa-planning", holder="elena")
        miss = self.task("ssa-payments")["near_miss"]
        self.assertTrue(miss["text"].startswith("Elena is a preferred future payee in your records."))
        self.assertEqual([record["person"] for record in miss["records"]], ["Elena", "Elena"])

    def test_one_form_on_file_rule_follows_the_authority(self):
        self.store._db.execute("""
            MATCH (a:Authority {id:'medicare-claims'})
            SET a.checks = ['one-on-file'], a.conflict_note = 'Two Medicare forms appear current.'
        """)
        self.additional_record("medicare-claims")
        task = self.task("medicare-claims")
        self.assertEqual(task["status"], "check")
        self.assertEqual(task["reason"], "Two Medicare forms appear current.")

    def test_qualification_rule_follows_the_authority(self):
        self.store._db.execute("MATCH (a:Authority {id:'medicare-claims'}) SET a.checks = ['qualification']")
        self.assertEqual(self.task("medicare-claims")["status"], "check")
        self.store._db.execute("MATCH (a:Authority {id:'va-claim'}) SET a.checks = []")
        self.change("va-claim", "qualification", "unknown")
        self.assertEqual(self.task("va-claim")["status"], "covered")

    def test_bundle_rule_follows_the_authority(self):
        self.store._db.execute("MATCH (a:Authority {id:'va-claim'}) SET a.checks = ['qualification', 'bundle']")
        self.assertEqual(self.task("va-claim")["status"], "check")
        self.store._db.execute("MATCH (a:Authority {id:'irs-incapacity'}) SET a.checks = ['qualification']")
        self.change("irs-incapacity", "bundle", "incomplete")
        self.assertEqual(self.task("irs-incapacity")["status"], "covered")

    def test_preference_rank_follows_the_task(self):
        self.store._db.execute("MATCH (t:Task {id:'ssa-planning'}) SET t.rank = 2")
        self.assertEqual(self.task("ssa-planning")["status"], "check")
        self.change("ssa-planning", "designation_order", 2)
        self.assertEqual(self.task("ssa-planning")["status"], "covered")

    def test_time_limit_rule_follows_the_authority(self):
        self.store._db.execute("MATCH (a:Authority {id:'medicare-claims'}) SET a.time_limited = false")
        with self.assertRaises(ValueError):
            self.store.edit("medicare-claims", "elena", "active", "2027-06-30")
        self.assertFalse(self.record("medicare-claims")["time_limited"])
        self.assertTrue(self.record("va-claim")["time_limited"])

    def test_every_cited_source_reaches_the_task(self):
        sources = self.task("va-claim")["sources"]
        self.assertEqual([source["url"] for source in sources], [
            "https://www.ecfr.gov/current/title-38/chapter-I/part-14/subject-group-ECFRe2d861683c66a39/section-14.630",
            "https://www.ecfr.gov/current/title-38/chapter-I/part-14/subject-group-ECFRe2d861683c66a39/section-14.631",
            "https://www.vba.va.gov/pubs/forms/VBA-21-22A-ARE.pdf",
        ])
        self.assertEqual([source["primary"] for source in sources], [True, False, False])
        self.assertTrue(all(source["checked"] == "2026-11-30" for source in sources))

    def test_store_refuses_a_graph_missing_its_rules(self):
        self.store.close()
        db = relate.connect(str(self.path))
        db.execute("MATCH (:Authority {id:'va-claim'})-[g:GRANTED_BY]->() DELETE g")
        db.execute("MATCH (a:Authority {id:'medicare-claims'}) REMOVE a.checks")
        db.close()
        with self.assertRaises(ValueError) as refused:
            Store(self.path)
        self.assertIn("va-claim", str(refused.exception))
        self.assertIn("medicare-claims", str(refused.exception))
        self.assertIn("reset", str(refused.exception))

    def test_store_refuses_rule_data_the_queries_would_misread(self):
        self.store.close()
        db = relate.connect(str(self.path))
        db.execute("MATCH (:Authority {id:'irs-incapacity'})-[g:GRANTED_BY]->() REMOVE g.in_advance")
        db.execute("MATCH (a:Authority {id:'ssa-claim'}) SET a.checks = ['qualifcation']")
        db.execute("MATCH (a:Authority {id:'va-information'}) REMOVE a.conflict_note")
        db.close()
        with self.assertRaises(ValueError) as refused:
            Store(self.path)
        for identifier in ("irs-incapacity", "ssa-claim", "va-information"):
            self.assertIn(identifier, str(refused.exception))
        self.assertNotIn("irs-capable", str(refused.exception))

    def test_seed_refuses_to_publish_incomplete_rule_data(self):
        from unittest import mock
        import app.store

        with tempfile.TemporaryDirectory() as directory:
            graph = Path(directory)
            script = (app.store.GRAPH / "seed.cypher").read_text()
            granted = "(auth)-[:GRANTED_BY {in_advance: true}]->(subject)"
            (graph / "seed.cypher").write_text(script.replace(granted, "(auth)-[:GRANTED_BY]->(subject)", 1))
            target = graph / "rebuilt.rl"
            with mock.patch.object(app.store, "GRAPH", graph), self.assertRaises(ValueError) as refused:
                seed(target)
            self.assertIn("ssa-planning", str(refused.exception))
            self.assertFalse(target.exists())

    def test_page_reads_only_fields_the_store_provides(self):
        self.store.availability("maya", False)  # a gap with a near-miss, so every optional part is present
        state = self.store.state()
        self.assertLessEqual({"day", "people", "records", "tasks", "scenario_note"}, set(state))
        task_fields = {"id", "title", "agency", "kind", "status", "reason", "authority", "who_can_grant",
                       "next_step", "findings", "sources", "near_miss"}
        for task in state["tasks"]:
            self.assertLessEqual(task_fields, set(task))
            self.assertTrue(task["who_can_grant"]["text"] and task["who_can_grant"]["tag"])
            for item in task["findings"]:
                self.assertLessEqual({"record", "title", "person", "status", "text", "matter", "details",
                                      "start", "end", "duration"}, set(item))
            for source in task["sources"]:
                self.assertTrue(source["title"] and source["url"] and source["checked"])
        miss = next(task["near_miss"] for task in state["tasks"] if task["id"] == "ssa-payments")
        self.assertTrue(miss["text"] and miss["source"]["title"] and miss["source"]["url"])
        self.assertTrue(all(record["title"] and record["person"] for record in miss["records"]))
        for record in state["records"]:
            self.assertLessEqual({"id", "title", "person", "status", "start", "end", "duration",
                                  "time_limited", "agency"}, set(record))
        for person in state["people"]:
            self.assertLessEqual({"id", "name", "role", "available", "subject", "capacity"}, set(person))

    def test_why_path_separates_each_record_from_its_finding(self):
        self.store.availability("maya", False)
        [item] = self.task("ssa-payments")["findings"]
        self.assertEqual(item["title"], "SSA payee appointment notice")
        self.assertEqual((item["person"], item["status"]), ("Maya", "gap"))
        self.assertEqual(item["text"], "Maya is unavailable.")
        self.assertEqual(item["matter"], "Monthly retirement benefits")
        self.store._db.execute("MATCH (r:Record {id:'ssa-payments'}) DETACH DELETE r")
        [missing] = self.task("ssa-payments")["findings"]
        self.assertIsNone(missing["title"])
        self.assertEqual((missing["status"], missing["text"]), ("gap", "There is no matching family record."))

    def test_records_follow_the_page_order(self):
        records = self.store.state()["records"]
        self.assertEqual([record["id"] for record in records], [
            "ssa-payments", "ssa-planning", "ssa-claim", "medicare-claims", "va-information",
            "va-claim", "va-payments", "irs-information", "irs-capable", "irs-incapacity"])
        self.assertEqual(records[0]["agency"], "Social Security")

    def test_covered_task_names_its_record_and_end_date(self):
        task = self.task("medicare-claims")
        self.assertEqual(task["reason"], "Elena's CMS-10106 claims release covers this through December 31, 2027.")
        [item] = task["findings"]
        self.assertEqual((item["start"], item["end"], item["duration"]), ("2026-01-01", "2027-12-31", "dated"))
        self.assertEqual(self.task("ssa-payments")["reason"], "Maya's SSA payee appointment notice covers this.")
        self.assertEqual(self.task("ssa-planning")["reason"], "Elena's advance designation receipt covers this.")

    def test_each_task_has_a_short_who_can_grant_tag(self):
        self.store.availability("maya", False)
        self.store.availability("elena", False)
        self.assertEqual(self.task("ssa-payments")["who_can_grant"]["tag"], "Only Social Security can appoint")
        self.assertEqual(self.task("medicare-claims")["who_can_grant"]["tag"], "Frank can sign now")
        self.assertEqual(self.task("irs-incapacity")["who_can_grant"]["tag"], "Needs a document signed earlier")

    def test_scenario_note_states_the_recorded_capacity(self):
        self.assertEqual(self.store.state()["scenario_note"],
                         "Your records show Frank can sign. The scenario below shows what would apply"
                         " if Frank could no longer sign.")
        self.store._db.execute("MATCH (p:Person {subject: true}) SET p.capacity = 'incapacity'")
        self.assertEqual(self.store.state()["scenario_note"],
                         "Your records show Frank can no longer sign. The scenario below shows what would"
                         " apply if Frank still could.")

    def test_a_scenario_tag_never_states_capacity_as_recorded(self):
        self.store._db.execute("MATCH (p:Person {subject: true}) SET p.capacity = 'incapacity'")
        self.assertEqual(self.task("medicare-claims")["who_can_grant"]["tag"], "Frank can no longer sign")
        scenario = self.task("irs-capable")
        self.assertEqual(scenario["kind"], "scenario")
        self.assertEqual(scenario["who_can_grant"]["tag"], "In this scenario, Frank can sign now")

    def test_near_miss_names_the_record_it_points_to(self):
        self.store.availability("maya", False)
        near = self.task("ssa-payments")["near_miss"]
        self.assertEqual(near["records"], [{"title": "Advance designation receipt", "person": "Elena"}])

    def test_future_preference_cannot_explain_current_appointment_gap(self):
        self.change("ssa-planning", "valid_from", "2026-12-01")
        self.store.availability("maya", False)
        task = self.task("ssa-payments")
        self.assertEqual(task["status"], "gap")
        self.assertFalse(task["near_miss"])

    def test_subject_cannot_provide_backup_or_expire_a_designation(self):
        self.store._db.execute("""
            MATCH (r:Record {id:'ssa-payments'})-[rel:NAMES]->(p),(f:Person {id:'frank'})
            DELETE rel CREATE (r)-[:NAMES]->(f)
        """)
        self.assertEqual(self.task("ssa-payments")["status"], "gap")
        with self.assertRaises(ValueError):
            self.store.edit("ssa-planning", "elena", "active", "2026-12-15")

    def test_every_va_holder_unavailable_is_a_gap(self):
        self.additional_record("va-information")
        self.store.availability("maya", False)
        self.store.availability("elena", False)
        self.assertEqual(self.task("va-information")["status"], "gap")

    def test_time_limit_follows_designation_authority(self):
        self.additional_record("ssa-planning")
        with self.assertRaises(ValueError):
            self.store.edit("second", "maya", "active", "2027-01-01")
