# Goldfish Review Report

**Target:** `/Users/ankithemantlade/Desktop/Hackathon/neo4j/docs/design/rules-in-the-graph.md` (`Lines 1-141`)

Stage 5, initial zoom-out review · Mode: REVIEW · November 30, 2026

## Reviewer Status

| Reviewer | Status |
| --- | --- |
| `egm-zoom-out` | completed |
| `egm-inventive-catalyst` | completed |

Both reviewers ran once in fresh contexts and returned full reports. Neither needed a retry.

- `egm-zoom-out` applied the zoom-out standard. The design passed its context-sufficiency prerequisite (section 0). It reported 2 Major and 4 Nit.
- `egm-inventive-catalyst` had no document standard. It reported 3 Major and 1 Nit, plus one observation outside its lens, merged into Finding 8. Its persona rates findings as advisory Major or Nit, with no Blocker level.

**Severity breakdown after deduplication:** 0 Blocker, 5 Major, 5 Nit. Ten findings came from eleven reported items.

### Reading this report

- **Paths and short names.**
  - Paths are relative to `/Users/ankithemantlade/Desktop/Hackathon/neo4j`.
  - "PRD" is `Caregiver Permission Check PRD.md`.
  - "Consolidated review" is `reviews/consolidated_review_report.md`.
  - "Ticket NN" is the file numbered NN in `.scratch/review-follow-ups/issues/`.
- **The code changed while the reviewers worked.**
  - Ticket 03 (Step 1) closed during this review. It was "built test-first against the draft design in ticket 02 while its EGM review was still running" (ticket 03, line 17).
  - Much of Step 2 is also in the working tree:
    - `checks`, `time_limited`, `conflict_note` and `rank`
    - the near-miss pair's holder roles and the near-miss `ORDER BY`
    - tests for all of these
  - The target matches the text both reviewers cited. Every target line in this report was checked against it.
  - The reviewers read the code before or during these edits, so their code line numbers had drifted. This report points code references at the working tree as it stood at synthesis.
  - Facts the working tree has since removed, such as `Authority.origin`, are attributed to the committed seed.
  - The design's own code references also describe the committed code. These are Problem 1 (line 11) and the model table's "Replaces" column.
- **Synthesizer notes.** A "Synthesizer note" records a check made at synthesis. It is not a reviewer finding.

## Prioritized Findings (Blockers -> Major -> Nits)

No Blockers were reported.

### 1. A missing or misspelled rule property lets a record pass, and nothing checks the model's invariants - Severity: Major

* **Reviewer Lens:** `egm-inventive-catalyst`
* **Affected Scope:**
  - Lines 34-35 and 41-42 (Proposed graph model)
  - Lines 54-61 (How a status is decided)
  - Line 88 (Editor and validation)
* **Discrepancy Description**:
  - **A missing `checks` list lets the record through.**
    - Line 61 notes a fixed property of the query language: `IN` on a missing list returns null. The design's answer is a convention: "every authority must carry `checks`". The null is fine, but the default it falls back to lets the record through.
    - The data checks come ahead of `valid` in the finding precedence. A null test is skipped, and the record falls through to covered.
    - An authority with no `checks`, or with a misspelled entry, silently loses its qualification, bundle and one-on-file checks.
  - **A missing `time_limited` would allow an end date.**
    - Line 88 refuses an end date when `time_limited` is false. Read literally, a missing value is not false.
    - So an advance designation would accept an end date. The rule tests forbid that today (`tests/test_rules.py` lines 297-304 and 312-315).
  - **Nothing checks the model table's four invariants:**
    - `checks` on every authority (line 34)
    - `time_limited` on every authority (line 35)
    - one `GRANTED_BY` per authority (line 41)
    - exactly one primary `CITES` (line 42)
  - The Risks section relies on the agreement test (line 110; `tests/test_walkthrough.py` lines 56-62). That test proves the shipped store equals the seed, not that the seed obeys these rules.
  - The design's purpose is to make adding a task a data-only change (line 11). So the next data edit is where an omission is most likely. The PRD names a wrong rule as the biggest risk (PRD line 232).
* **Rationale & Recommendation**:
  - Make data omissions fail closed:
    - Allow an end date only when `time_limited` is true.
    - Turn a missing `checks` list or `GRANTED_BY` into a check-level finding, placed ahead of `valid`.
    - Check all four invariants in one query that runs in `seed` and when the store opens. If one fails, refuse to serve and name the authority.
  - Declared secondary liabilities:
    - A forgotten property shows "Check with the agency" on a row that should be covered. That is visible noise instead of silent false coverage, but it can still reach a recording.
    - A new check-level finding needs a description and a place in the precedence that line 26 promises not to change. Reusing `unclear` avoids that, but it blames the family record for a data-entry error.
    - The invariant query costs a little every time the store opens, and it must be updated with every schema change.
* **Synthesizer note:**
  - The working-tree store already fails closed on `time_limited`: `if end and not rows[0]["time_limited"]` (`app/store.py` line 185). Design line 88 does not say this.
  - The `checks` tests still fail open (`graph/queries.cypher` lines 25, 28 and 43).
  - A missing `GRANTED_BY` now drops the whole row, because the query requires that pattern (line 7).

### 2. Existing working copies are never brought up to the new graph shape - Severity: Major

* **Reviewer Lens:** `egm-inventive-catalyst`
* **Affected Scope:**
  - Line 110 (Risks)
  - Lines 116, 126-128 and 139-141 (Detailed Implementation Plan)
* **Discrepancy Description**:
  - **The app reads a working copy that the plan never updates.**
    - The plan keeps graph and code in step by rebuilding the shipped store (lines 110, 116, 128 and 141).
    - The app and the README's raw `relate query` command read the working copy `.demo/family.rl` instead (README lines 17 and 31).
    - That copy is made from the baseline only when it does not already exist (`app/server.py` lines 49-50). It keeps edits across runs and is gitignored (`.gitignore` line 1). One exists in this checkout.
  - **An old copy would give wrong answers.**
    - Step 1 removes `Task.kind` and `Person.scenario` (line 126). It works out `kind` from properties an old copy lacks (lines 45-48).
    - An old copy would therefore label every row `current`. The headline pinned at "8 of 8" (`tests/test_walkthrough.py` line 33) would then count the scenario row, which the approved review keeps out of it (consolidated review line 21).
    - The fix code would have no `GRANTED_BY` to read.
  - **If `state()` raises instead, the user cannot recover from the page.**
    - GET `/api/state` returns a server error (`app/server.py` lines 96-97).
    - The page then never shows `#workspace`.
    - The Reset demo button is inside that workspace (`app/static/index.html` lines 26-47, button at line 38), so it cannot be reached.
  - **The test suite cannot see this.** Every test seeds a fresh temporary store, so the suite stays green while the local app, and anything recorded from it, is wrong. A fresh clone is unaffected.
* **Rationale & Recommendation**:
  - Treat the working copy as disposable and check it when the store opens. Start in Step 1, the first step that changes the graph shape:
    - Stamp the seeded graph with a schema identifier, for example a hash of `seed.cypher` taken at seed time.
    - In `working_store`, compare the working copy's stamp with the baseline's.
    - On a mismatch, either re-copy through the existing `copy_baseline` path and tell the user their demo edits were reset, or refuse to start and say what to do.
  - Declared secondary liabilities:
    - Demo edits are discarded at every schema change. A seed hash also changes on wording-only edits, so the reset must be announced.
    - A faulty comparison, for example a copy path that drops the stamp, would re-copy and wipe edits on every launch. A test should open a copied store twice.
    - The stamp adds one node or property to the agreement snapshot.
    - Refusing instead of re-copying adds a manual step after each implementation step.
* **Synthesizer note:**
  - With the working-tree query, an old copy hits the "`state()` raises" case above, not the mislabeling case.
  - The query requires `GRANTED_BY` (`graph/queries.cypher` line 7). So a copy made before Step 1 returns no task rows, and `Store.state()` then raises. For example, it reads `tasks[0]` at `app/store.py` line 154.
  - The page shows its load error and Reset cannot be reached.
  - `app.server inspect` exits with an uncaught exception, because `main` catches only `ValueError` and `OSError` (`app/server.py` line 168).
  - I could not tell whether the existing `.demo/family.rl` was created before Step 1.

### 3. Whether a fix route is the only one is a rule, but the design hard-codes it into one sentence per fix code - Severity: Major

* **Reviewer Lens:** `egm-inventive-catalyst`
* **Affected Scope:**
  - Lines 63-75 (Who can fix it)
  - Line 41 (`GRANTED_BY`)
  - Line 18 (Goals)
  - Line 112 (Risks)
  - Line 123 (Step 1 tests)
* **Discrepancy Description**:
  - **Exclusivity stays in code.**
    - The design moves who grants a permission into data. Whether that is the only route stays in the store's table, which maps each fix code to a sentence.
    - That breaks the design's goal that every rule affecting a message lives on the node or relationship it describes (line 18).
    - It also makes one sentence serve every authority that shares a code.
  - **Two example sentences claim exclusivity:**
    - "Only SSA can appoint someone for this" (line 69)
    - "only a document Frank signed earlier can cover this" (line 72)
  - **The IRS incapacity row always makes that claim.**
    - Every row carries a fix code (line 65). Its sentence shows on every gap and check, or in the Why? panel when the row is covered (line 75).
    - So the IRS incapacity row always carries `signed-before`, as the Step 1 test at line 123 confirms.
    - For that row, the approved review says "Avoid implying this is the only route" (consolidated review line 49).
  - The legal-advice mitigation (line 112) relies on conditional phrasing. A claim that something is the only route is not conditional.
  - **One `GRANTED_BY` per authority is too few.**
    - Line 41 allows one `GRANTED_BY` per authority.
    - The approved review records a second signer for CMS-10106: "a documented personal representative may sign" (consolidated review line 43).
    - For sources, the design already allows one or more with exactly one marked primary (line 42).
* **Rationale & Recommendation**:
  - Keep the route and whether it is the only route as separate facts:
    - Add an `exclusive` property to `GRANTED_BY`, backed by the authority's cited source.
    - Set it true for the SSA payee and VA fiduciary appointments. The PRD supports this for authority that "comes only from an agency's appointment (rows 1 and 7), so no family document can substitute for it" (PRD line 71).
    - Set it false for the IRS durable route.
    - The store uses "only" in a sentence only when `exclusive` is true.
    - If another kind of grantor is modeled later, allow one or more `GRANTED_BY` per authority with one marked primary, the same shape as `CITES`.
  - Declared secondary liabilities:
    - The sentence table doubles, or sentences are built from fragments. That makes the "in your records" wording harder to review.
    - Each `exclusive: true` becomes an explicit legal claim that needs its own source and checked date (PRD line 234).
    - Rows with several routes get longer, and rows already show a status, reason, fix sentence, next step and near-miss.
* **Synthesizer note:**
  - The shipped Step 1 sentence for `signed-before` still claims exclusivity: "so only a document {subject} signed earlier counts" (`app/store.py` lines 65-66).
  - Ticket 03 requires the agency claim: "say that only the agency can appoint someone" (ticket 03, line 10). This recommendation keeps that claim for the two agency appointments.
  - This finding pulls against Finding 4. See Cross-finding tensions.

### 4. `GRANTED_BY` duplicates facts the graph already holds - Severity: Major

* **Reviewer Lens:** `egm-zoom-out`
* **Affected Scope:** Lines 41, 65, 106 and 126
* **Discrepancy Description**: Line 106 calls a property "Simpler, and the strongest alternative". None of the three reasons it gives for a relationship needs one.
  - **"Follow a path to the agency."**
    - Every authority already has `ISSUED_BY` to its agency.
    - The coverage query already finds and returns each row's agency: `(t)-[:AT]->(ag:Agency)` and `ag.name AS agency` (`graph/queries.cypher` lines 5 and 45).
    - For the two agency-appointed authorities, a `GRANTED_BY` edge to the agency repeats `ISSUED_BY`. The working-tree seed now carries both edges side by side (`graph/seed.cypher` lines 24-25 and 129-130).
  - **"Reads Frank's capacity from his node."** Either option can do that through the existing `subject: true` flag (`graph/seed.cypher` line 2, `graph/queries.cypher` line 4).
  - **"Replaces an unread label."**
    - Giving `Authority.origin` a fixed set of values also replaces the label, and adds nothing.
    - The committed seed's `origin` values already encode the three kinds of grant: "Agency appointment"; "Signed appointment" and "Signed authorization"; "Planning preference" and "Prior durable authorization".
    - The PRD treats the kind of grant as a fact about the Authority: "whether it comes from a signature or an agency appointment" (PRD line 86) and "the two kinds of authority origin" (PRD line 235).
  - **Other costs:**
    - The relationship still needs a property (`in_advance`), so one fact is stored two ways.
    - It ties eight agency-rule nodes to one family member, who has no relationships in the committed seed. "The person receiving care signs" is a fact about the rule. "Frank is that person" is a fact about the family.
* **Rationale & Recommendation**:
  - Give `Authority.origin` three fixed values, for example `agency`, `signature` and `advance-signature`, and read it in the coverage query.
  - Name the agency from the `ag` value the query already returns.
  - Turn fix codes into sentences with the existing `DESCRIPTIONS` and `describe` pattern (`app/store.py` lines 41-57 and 71-73).
  - If the real reason for the relationship is to show judges a visible grant path, say so under Alternatives considered. PRD line 235 hints at this with "real structure to inspect". Even then, reuse `ISSUED_BY` for the agency case.
* **Synthesizer note:**
  - Step 1 has already landed this shape. The seed carries `GRANTED_BY`, the query reads `grantor:Agency` and `given.in_advance` (`graph/queries.cypher` lines 55-59), and `origin` is gone.
  - The sentence table already follows the `DESCRIPTIONS` pattern (`FIXES`, `app/store.py` lines 60-68).
  - Adopting this finding now means a follow-up commit that changes the data shape. Ticket 03's closing comment anticipates such commits.

### 5. The design builds and tests the inside of a capacity simulator that its non-goals rule out - Severity: Major

* **Reviewer Lens:** `egm-zoom-out`
* **Affected Scope:** Lines 20, 27, 38-40, 45-50, 65, 70, 73, 124 and 126
* **Discrepancy Description**: Line 27 rules out any control for capacity: "Capacity remains a fixture fact". Since nothing in the running app can change capacity:
  - **Working out `kind` changes nothing a user sees.**
    - The derivation gives "the same ten labels as now" (line 50).
    - Replacing the stored `Task.kind` with `Task.planning`, `Task.applies_when` and a derivation therefore adds work without changing the result.
    - The approved review asked for explicit labels, with the scenario recorded as a fixture fact (consolidated review line 21).
  - **The `cannot-sign` code (line 73) can never appear in the shipped product.**
    - The only row that describes incapacity is the IRS incapacity row. Its authority is signed in advance, so it gets `signed-before`.
    - Frank is recorded as capable (`graph/seed.cypher` line 2), and nothing changes that.
  - **The capacity swap test (line 124) creates a state no user can reach, and in that state the design's own wording breaks.**
    - By line 65, the IRS capable row would still get `sign-now`. Its example sentence begins "Your records show Frank can still sign" (line 70), while Frank's recorded capacity is incapacity.
    - The IRS note the design leaves in place (Finding 8) would still say Frank "can sign for himself".
    - The README presents this row as a fixed hypothetical (README lines 23 and 51).
* **Rationale & Recommendation**:
  - Keep `Task.kind` stored and delete only the unread `Task.scenario`.
  - Rename `Person.scenario` to `capacity` only if the fix sentences cite it.
  - Drop `Task.planning`, `Task.applies_when`, the `kind` derivation, `cannot-sign` and the capacity swap test.
  - Work out the fix code from the kind of grant (Finding 4) and the stored `kind`. That leaves the four codes that can actually occur: `agency-appoints`, `sign-now`, `sign-in-advance` and `signed-before`.
* **Synthesizer note:**
  - The tickets require this derivation:
    - Ticket 02 asks the design to cover "which rows apply under Frank's recorded capacity" (ticket 02, line 3).
    - Ticket 04 requires that "Whether a row is current or a scenario follows Frank's recorded capacity" (ticket 04, line 10).
  - Resolving this finding therefore means amending those tickets, or saying in the design why the derivation is worth having without a capacity control.
  - The working-tree store starts scenario rows with "In this scenario" (`app/store.py` line 100). That avoids the line 70 contradiction in code, but not in the design text.
  - The capacity swap test reaches `cannot-sign` only through a direct database write (`tests/test_rules.py` lines 58-66).

### 6. Problem 1's main argument is about adding tasks, which the design rules out - Severity: Nit

* **Reviewer Lens:** `egm-zoom-out`
* **Affected Scope:** Lines 11, 26 and 103
* **Discrepancy Description**:
  - Line 11 says "Adding a task means editing all three files". But line 26 rules out new tasks, and the PRD fixes the scope at ten tasks (PRD lines 11 and 39).
  - Of the ten checks, only the no-end-date rule is written twice and inconsistently. The store keys it on the authority, and the page keys it on a record identifier.
  - The rest are single checks. Two of them split their wording across two files: the conflict sentence and the near-miss text.
  - Two reasons hold today: that one inconsistency, and letting judges read the rules in the graph (line 103; PRD lines 12 and 209).
  - Arguing from tasks that will never be added invites building for them.
* **Rationale & Recommendation**:
  - Restate Problem 1 around those two reasons.
  - Use them to decide what Step 2 keeps: an element stays only if it fixes a real defect or puts a rule where a judge can read it. Finding 7 lists elements that fail this test.
* **Synthesizer note:** The no-end-date inconsistency persists in the working tree. The store reads `time_limited` (`app/store.py` line 185), while the page still checks `record.id === "ssa-planning"` (`app/static/app.js` line 282).

### 7. Three Step 2 additions serve cases the product never reaches, or repeat another fact - Severity: Nit

* **Reviewer Lens:** `egm-zoom-out`
* **Affected Scope:** Lines 36, 43, 79, 84, 134 and 139
* **Discrepancy Description**:
  - **`holder_many` and naming every holder (lines 43, 79 and 134).**
    - A holder counts for the near-miss only if their planning record is valid.
    - Valid requires designation order 1 (the `order` check, line 58). So two eligible holders means two people both recorded as first choice.
    - The seed has one designation (`graph/seed.cypher` lines 35-39). The editor only changes existing records with one named person (`app/store.py` lines 183-184).
    - So only data inserted by a test reaches this case. Problem 3 (line 13) needs only the `ORDER BY`.
  - **The record's `authority` and `agency` fields (line 84).**
    - The design names nothing that reads them.
    - The editor (line 88) and the Step 2 page work (line 140) read only `time_limited`.
    - The page's record code uses neither field (`app/static/app.js` lines 280-304).
  - **`conflict_note` (line 36).** It appears "only on authorities with `one-on-file`". So the same rule is stored twice, once as the `checks` entry and once as the note, and the two must always agree.
* **Rationale & Recommendation**:
  - Keep the `ORDER BY` and one role phrase on the pair. Drop `holder_many` and the two-holder test (line 134).
  - Leave `authority` and `agency` out of the record payload until something reads them.
  - For the conflict note, choose one of these:
    - let the note's presence act as the check
    - build the sentence from the authority and agency names already in the row, as `DESCRIPTIONS` does (`app/store.py` lines 41-57)
* **Synthesizer note:**
  - Ticket 04 requires that "The near-miss names every eligible holder in a fixed order" (ticket 04, line 11). Dropping the first item therefore means amending that criterion.
  - In the working tree, the two-holder test creates its second holder with a direct database write (`tests/test_rules.py` lines 233-241, through `additional_record` at lines 193-198).
  - The `conflict_note` pairing is another unchecked invariant of the kind Finding 1 describes.

### 8. The IRS scenario note is listed as a problem, but nothing replaces it - Severity: Nit

* **Reviewer Lens:** `egm-zoom-out`; `egm-inventive-catalyst` (reported outside its lens)
* **Affected Scope:** Lines 7, 11, 32-43, 126-127 and 139-140
* **Discrepancy Description**:
  - Problem 1 counts the page's hard-coded IRS scenario note among the ten checks (line 11). The Summary says each check moves into the graph (line 7).
  - Neither the model table's "Replaces" column (lines 32-43) nor either step (lines 126-127 and 139-140) says what replaces it.
  - The note is keyed on the agency name "IRS" and says "In this demo, Frank can sign for himself" (now `app/static/app.js` lines 143-145). It is a claim about capacity, which Step 1's fix sentences make redundant.
* **Rationale & Recommendation**:
  - Delete the note in Step 1, because the fix sentences now say whether Frank can sign.
  - Add it to the "Replaces" column so all ten checks are accounted for.

### 9. Nothing defines the payload the page relies on, and the test named as the safeguard never runs the page - Severity: Nit

* **Reviewer Lens:** `egm-inventive-catalyst`
* **Affected Scope:**
  - Line 83 (What the page receives)
  - Line 111 (Risks)
  - Lines 120-125 and 127 (Step 1)
* **Discrepancy Description**:
  - **The named safeguard never runs the page.**
    - The design names the walkthrough test as the safeguard for payload changes (line 111).
    - That test checks store state, the headline, and that the inspect output matches the payload. It never runs `app.js` (`tests/test_walkthrough.py` lines 65-101).
  - **A missed page update fails silently.** The page reads fields that line 83 removes or reshapes, and none of them fails visibly:
    - The source link would point to "undefined".
    - "Official guidance" and "Source checked" would silently disappear.
    - An unconverted near-miss would read "[object Object]".
  - **Step 1's own feature is not tested on the page.** The fix sentence on every gap and check (lines 75 and 127) is tested only in the payload and the inspect output (lines 121-125).
* **Rationale & Recommendation**:
  - Add a contract test. For every row at each walkthrough step, it checks that each field the page reads is present and has the right type:
    - the fix sentence
    - a non-empty `sources` list with exactly one primary
    - the fields of the `near_miss` object
    - the record's `time_limited`
  - Have the page show its load error when a required field is missing, instead of rendering placeholders.
  - Declared secondary liabilities:
    - The field list is kept by hand next to `app.js` and can fall out of date with it.
    - A page that fails visibly turns a cosmetic gap into a missing workspace, which costs more during a recording.
* **Synthesizer note:**
  - The working-tree page already reads `task.fix.text` and the near-miss object (`app/static/app.js` lines 73 and 111-119), so the "[object Object]" case is handled.
  - It still reads the single `task.url`, `task.source` and `task.checked` fields (lines 58-64 and 76-77), which line 83 removes. Meanwhile `tests/test_rules.py` (lines 170-171 and 280-288) already expects `sources`.
  - Ticket 03 records a one-off headless Chromium check, not a test in the suite.

### 10. Some plan items repeat existing tests or cannot be scoped - Severity: Nit

* **Reviewer Lens:** `egm-zoom-out`
* **Affected Scope:** Lines 125 and 140
* **Discrepancy Description**:
  - **The line 125 test repeats an existing test.** It checks that the inspect output carries the fix sentence. But `tests/test_walkthrough.py` lines 90-101 already require the whole inspect output to equal the page's state, so any field the store adds is already checked.
  - **The pure-function refactor has no stated problem.** "Make `explain` and the near-miss pure functions" (line 140) refactors one helper. None of Problems 1-4 calls for it, and it is more detailed than the rest of the design.
  - **The dead-branch item cannot be scoped.** "Delete the dead branches named in the review" (line 140) refers to a list that does not exist. No recorded review names dead branches. Searching `reviews/` for "dead" finds only "deadline" (consolidated review lines 63 and 77).
* **Rationale & Recommendation**:
  - Drop the line 125 test.
  - Move the pure-function refactor to its own ticket, or tie it to a stated problem.
  - List the dead branches by file and line, or remove the item.
* **Synthesizer note:**
  - Ticket 04 has the same unscoped wording: "The dead code named in the review is gone" (ticket 04, line 14).
  - A wider search of `reviews/`, `.scratch/` and `docs/` finds no list either, so the gap starts before the design.

## Cross-finding tensions

- **How the grant is represented (Findings 3 and 4).**
  - Finding 4 replaces `GRANTED_BY` with an `origin` property that takes fixed values.
  - Finding 3 adds `exclusive` to `GRANTED_BY` and may allow several per authority.
  - Decide the shape once. Exclusivity can live on either shape: as a property beside `origin`, or on the edge. So Finding 3's wording fix does not depend on keeping the relationship.
- **Worked-out `kind` and old working copies (Findings 2 and 5).** Keeping a stored `Task.kind` (Finding 5) removes the mislabeling in Finding 2. Old working copies still need updating, because they would still lack the other new properties.
- **Where test effort goes (Findings 9 and 10).** Dropping the duplicate inspect-output test and adding a page contract test fit together.
- **Rule data stored twice (Findings 1 and 7).**
  - The `conflict_note` and `one-on-file` pairing is a fifth invariant.
  - One of Finding 7's options, letting the note's presence act as the check, removes this invariant instead of checking it.

## What the reviewers found sound

- **The central move and the alternatives** (`egm-inventive-catalyst`). Which rules apply moves into data, and what each rule means stays in one query. The comparison of alternatives (lines 103-106) is sound.
- **Context** (`egm-zoom-out`). The design gives enough context: its goal and motivation are clear. Problem 1's ten line references matched the committed code.
- **Problem 4 is real** (`egm-zoom-out`).
  - The open-ended checkbox has no `name` (`app/static/index.html` line 60), so the server never receives it.
  - The store quietly turns a dated record into an open one (`app/store.py` line 189).
- **Validating once in the store** (line 93; `egm-zoom-out`). It removes the type checks duplicated between `app/server.py` lines 130-139 and the store's public methods.
- **Several sources per authority** (line 42; `egm-zoom-out`). These are needed: the VA representation row needs three pages, and `extra_url` holds only one.
- **Rejecting check nodes for now** (line 105; `egm-zoom-out`). This is a sound call for what the project needs today.
