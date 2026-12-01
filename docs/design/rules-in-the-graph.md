# Rules in the graph

November 30, 2026 · Ticket 02 · Built in tickets 03 and 04, then revised after the EGM Stage 5 review (see `reviews/rules-in-the-graph/resolution.md`)

## Summary

Today the graph stores the facts, but code decides which rules apply to which task, keyed on hard-coded identifiers. Ten such checks are split across the coverage query, the Python store and the web page. This design moves each rule onto the graph node it describes and makes the queries read it. That gives the PRD's second user question an answer from the graph: *"Which gaps can Dad still fix by signing something now, and which need an agency to appoint someone?"* After the change, the same graph always produces the same answer and message, and no code names a specific task.

## Problem

1. **Rules are keyed to identifiers in three languages.** The coverage query tests task identifiers for qualified representatives (`graph/queries.cypher` line 23), the document bundle (line 26), preference rank (line 27) and one form on file (line 41). The store hard-codes the VA conflict sentence (`app/store.py` line 68), the SSA near-miss wording (line 110) and the no-end-date rule for designations (line 152). The page hard-codes the SSA link text (`app/static/app.js` line 95), the IRS scenario note (line 124) and the no-end-date rule again, keyed on a record identifier this time (line 229). The copies have already drifted: the store checks the designation's authority, while the page checks a record identifier, so the page offers an end date that the store then refuses. And a judge reading the graph cannot see any of these rules, because they live in code.
2. **Seeded facts nobody reads.** `Authority.origin`, `Person.scenario`, `Task.scenario` and `Source.extra_url` are in the seed but no query reads them. So the product cannot say who can grant a missing permission, Frank's recorded capacity has no effect, and second official sources never reach the user.
3. **Near-miss depends on row order.** The near-miss query has no `ORDER BY`, and the store keeps the last eligible row. With two eligible holders, which name appears depends on storage order.
4. **The choice between open-ended and unknown duration is enforced only in the browser.** A request with `end: null` silently turns a dated record into an open-ended one.

## Goals

- Each rule that affects a status, message or editor choice lives as data on the node or relationship it describes, and the queries read it there.
- Every row that is not covered can say who can grant the missing permission: Frank by signing, or the agency by appointing.
- The current/scenario label on a row follows Frank's recorded capacity instead of a stored label.
- The near-miss gives the same output for the same graph.
- The server enforces the open-ended choice.

## Non-goals

- New agencies, tasks or statuses. The status precedence approved in the consolidated review is unchanged.
- A control for changing Frank's capacity. The review rejected a capacity simulator. Capacity remains a fixture fact.
- Legal conclusions. Messages stay in "in your records" wording.

## Proposed graph model

| Element | Change | Meaning | Replaces |
|---|---|---|---|
| `Authority.checks` | New list, present on every authority, empty when there are no extra checks | Extra conditions a record must meet. `qualification`: the record confirms the named person is a qualified representative. `bundle`: the supporting documents are complete. `one-on-file`: the agency keeps one current form, so two current forms need a check. | Task identifiers in the query, lines 23, 26 and 41 |
| `Authority.time_limited` | New boolean on every authority | Whether a record of this kind can end on a date. False for the SSA advance designation. | The identifier checks at `store.py` 152 and `app.js` 229 |
| `Authority.conflict_note` | New, only on authorities with `one-on-file` | The sentence shown when two forms are current | `store.py` line 68 |
| `Task.rank` | New, optional | The task asks about the holder ranked at this position (1 for the first preferred future payee) | The `ssa-planning` check in the query, line 27 |
| `Task.planning` | New boolean, true only for the preference row | The row records a preference, not a permission to act | `Task.kind = 'planning'` |
| `Task.applies_when` | New, optional: `capable` or `incapacity` | The row applies only while Frank's capacity matches. When absent, the row always applies. | `Task.kind` (current or scenario) and `Task.scenario` |
| `Person.capacity` | Renamed from `scenario` on the subject | Frank's recorded capacity: `capable` or `incapacity` | `Person.scenario` |
| `(:Authority)-[:GRANTED_BY {in_advance}]->(grantor)` | New relationship, one per authority | Who can grant this permission: the subject, by signing, or the agency, by appointing. `in_advance` is true when Frank must sign while still capable, so that the document keeps working if he later loses capacity (the advance designation and the durable tax power). | `Authority.origin`, an unread label |
| `(:Authority)-[:CITES {primary}]->(:Source)` | Now one or more per authority, with exactly one marked primary | Every official page backing the rule, each with its own title and checked date | `Source.extra_url` |
| `CONFUSED_WITH` | Gains `holder_one` and `holder_many` | The role, singular and plural, that the near-miss names ("a preferred future payee" / "preferred future payees") | Wording in `store.py` line 110 and link text in `app.js` line 95 |

`Task.kind` stops being stored and is worked out from these facts:
- `planning` when `Task.planning` is true;
- `current` when the task has no `applies_when`, or its `applies_when` equals Frank's capacity;
- otherwise `scenario`.

With today's fixture (Frank capable), the result is the same ten labels as now.

Nothing in the page changes Frank's capacity; the review rejected a capacity control. Working the kind out anyway has three reasons:
- The consolidated review and the Spec code review both asked for the scenario to be a recorded fact that something reads.
- It replaces a stored label rather than adding one.
- The row labels, the who-can-grant sentences and their short tags can then never contradict the recorded fact. A scenario's tag opens with "In this scenario" wherever it states whether Frank can sign.

The fact changes the way availability does, by editing the family's data. The tests change it the same way.

**The graph must be complete.** `IN` on a missing list returns null, and a missing relationship drops a row from the coverage query. So an incomplete graph would show a row as covered, or hide it, without any error. The store therefore checks the graph's shape whenever it seeds or opens one:
- every authority has `checks` naming only checks the coverage query knows, `time_limited`, exactly one `GRANTED_BY` carrying `in_advance`, exactly one primary source, and a `conflict_note` if it checks for one form on file;
- every task has exactly one `REQUIRES` and one `AT`;
- there is one subject, with a recorded capacity.

If any check fails, seeding stops, or the store refuses to open and names what is missing. A working copy made before a schema change fails this check and is told to run `app.server reset`, which replaces it with the shipped records. The store also allows an end date only when `time_limited` is true, so a missing flag fails closed.

## How a status is decided

The finding precedence and the three statuses stay as they are. Four checks keyed to identifiers become data checks:

- `qualification` when `'qualification' IN a.checks` and the record does not confirm that the named person is the qualified representative;
- `bundle` when `'bundle' IN a.checks` and the bundle is not complete;
- `order` when `t.rank` is set and the record's designation order differs from it;
- conflict when `'one-on-file' IN a.checks` and more than one form is current.

A spike on November 30 confirmed that Relate 1.4.0 supports what this needs: list properties with `IN`, label tests in `CASE`, pattern comprehension and `COLLECT` subqueries. `IN` on a missing list returns null, so every authority must carry `checks`.

## Who can grant it

The coverage query works out a *who-can-grant code* for every row from the `GRANTED_BY` path and the capacity the row describes. That capacity is the row's `applies_when` if it has one, otherwise Frank's recorded capacity. The store turns each code into one sentence. The page and the command-line inspect output show that same sentence. Example wording:

| Fix code | When | Example sentence |
|---|---|---|
| `agency-appoints` | Granted by an agency | Only SSA can appoint someone for this. A family document cannot replace the appointment. |
| `sign-now` | Granted by Frank's signature, and Frank is capable | Your records show Frank can still sign, so Frank can sign a new form naming someone available. |
| `sign-in-advance` | Must be signed in advance, and Frank is capable | Frank can sign this now, while your records show Frank can sign, so it keeps working later. |
| `signed-before` | Must be signed in advance, and the row describes incapacity | In this scenario Frank can no longer sign, so this route needs a document Frank signed earlier. |
| `cannot-sign` | Granted by Frank's signature, and the row describes incapacity | In this scenario Frank can no longer sign a new form. Ask the agency what it accepts. |

On every gap and check, the row shows a short tag saying who can grant the permission, and the agency's next step. The full sentence is in the Why? panel, which also keeps the next step for a covered row.

A sentence names one route and claims exclusivity only where the cited source supports it. For agency appointments ("A family document cannot replace the appointment"), the SSA payee and VA fiduciary sources say a power of attorney does not count (PRD line 71). The IRS incapacity sentence describes one modeled route and does not say it is the only one, as the consolidated review requires. The opening of each sentence follows the row's kind: "Your records show" for current and planning rows, "In this scenario" for scenario rows.

## Near-miss

The near-miss query gains `ORDER BY` on the task and the holder's name. The store keeps every eligible holder in that order. The sentence names all of them, using the pair's `holder_one` or `holder_many` role, followed by the pair's explanation. The link text is the title of the cited source. The page shows the message as the store sends it, with nothing hard-coded.

## What the page receives

- **Task:** gains `who_can_grant` (code, sentence and short tag) and `sources` (title, link, checked date, primary). The single `source`, `url` and `checked` fields go. `kind` keeps its values but is now worked out from graph facts. `near_miss` becomes an object holding the sentence and the source title and link.
- **Record:** gains `agency` (the editor groups records by it) and `time_limited`. It keeps `start`, `end` and `duration`.
- **Person:** gains `capacity`.
- **State:** gains `scenario_note`, which the store writes from the subject's capacity ("Your records show Frank can sign…"). The page shows it above any agency group that holds a scenario, replacing the note hard-coded for the IRS, so the page never decides what a capacity means.

A contract test at the store seam lists every field the page reads, so a payload change that breaks the page fails the suite. The page itself is checked by screenshots, as agreed for this project.

## Editor and validation

- The store refuses an end date when the record's authority has `time_limited` false. The page hides the end-date field for those records, using `time_limited` from the payload.
- The record request gains a required `open_ended` boolean:
  - An end date means the record's duration is `dated`.
  - No end date with `open_ended` true means `open`.
  - No end date with `open_ended` false keeps an `open` or `unknown` duration, and is refused when the record is currently `dated`.
  - An end date with `open_ended` true is refused, because the two contradict each other.
- Values are validated in one place, the store's public methods, which the server, the command line and the tests all call. The server checks only the shape of the request: a JSON object of the expected size with exactly the expected keys. The server reports only `ValueError` as a bad request, so a programming error comes back as a server error instead of looking like the user's mistake.

## Sources

Each authority cites every page the consolidated review approved:
- The VA representation row cites the eCFR pages for 38 CFR 14.631 and 14.630 listed in the review, plus the VA Form 21-22a instructions.
- The VA disclosure and IRS incapacity rows also cite the second page each already records in `extra_url`.

## Alternatives considered

1. **Keep the rules in code, keyed to identifiers.** This is the current state. Rejected: the decisions stay split across three languages and are already out of step, and the graph cannot show judges the rules.
2. **Store the rule flags on the task instead of the authority.** Rejected: qualification, documentation and one-form-on-file are properties of the permission itself. Only rank depends on what the task asks.
3. **Model the checks as nodes, `(:Authority)-[:NEEDS]->(:Check)`.** Rejected for now: no query or user question walks from one check to another, so a list is enough.
4. **Use a `grant` property instead of `GRANTED_BY`, and reuse `ISSUED_BY` for agency appointments.** Simpler, and the strongest alternative. The review raised it, since an agency's `GRANTED_BY` points at the same node as `ISSUED_BY`. Kept the relationship for two reasons:
   - Who can grant a permission becomes a path a judge can query in Relate, which serves the PRD's "every status is a path query" criterion.
   - For signed permissions it leads to Frank's node, whose recorded capacity the sentence reads. A property would still need that lookup.

   It replaced the unread `origin` label rather than adding to it.
5. **Mark exclusivity on `GRANTED_BY` with an `exclusive` flag.** Rejected: each flag would be a separate legal claim needing its own source. The two exclusive sentences are already backed by the cited SSA and VA pages, and the IRS sentence no longer claims exclusivity.
6. **Stamp each seeded graph with a hash of the seed, and reset working copies on a mismatch.** Rejected: a wording-only seed change would wipe demo edits. The shape check catches every schema change that would break the queries, and `reset` is one command.

## Risks

- **The shipped store drifts from the seed.** Ticket 01's agreement test fails on any difference, and every step rebuilds the shipped store from the seed.
- **A payload change breaks the page.** Each step changes the store, the page and their tests in the same commit, and the walkthrough test checks all ten rows.
- **A who-can-grant sentence reads as legal advice.** The sentences are conditional ("while your records show"), name the agency, and sit beside the official source.

## Detailed Implementation Plan

Each step writes failing tests first, then makes the smallest change that passes them. Each step finishes with the full suite green, the shipped store rebuilt from the seed, and a commit.

### Step 1: Who can grant each missing permission (ticket 03)

1. Tests:
   - With Maya unavailable, SSA payments carries the `agency-appoints` code and its next step.
   - With Elena unavailable, the Medicare claims call carries `sign-now`.
   - With the incapacity packet revoked, the IRS incapacity row carries `signed-before`.
   - Setting Frank's capacity to `incapacity` swaps which IRS row is current.
   - The command-line inspect output carries the same who-can-grant sentence. The walkthrough test already covers this, because it requires the inspect output to equal the page's state, so no separate test was written.
2. Seed: add `GRANTED_BY`, `Person.capacity`, `Task.planning` and `Task.applies_when`. Remove `origin`, `Task.kind`, `Task.scenario` and `Person.scenario`.
3. Coverage query: work out `kind` and the who-can-grant code. Store: add the who-can-grant sentences. Page: show the who-can-grant sentence and next step on every gap and check.
4. Rebuild the shipped store and run the agreement and walkthrough tests.

### Step 2: The remaining rules (ticket 04)

1. Tests:
   - A rule test for each flag, setting the flag on a different authority to prove the identifier no longer matters.
   - The near-miss names both holders, in order, when two are eligible.
   - The no-end-date rule follows `time_limited`.
   - A `null` end without `open_ended` is refused for a dated record.
   - Every source reaches the payload.
   - Unexpected errors return 500.
2. Seed: add `checks`, `time_limited`, `conflict_note`, `rank`, multiple `CITES` with source nodes, and the pair's holder roles.
3. Queries: replace the identifier checks and add the near-miss ordering. Store: delete the identifier checks, make the presenter (`present`, formerly `explain`) and the near-miss pure functions of the query rows, because UB Mode keeps business logic out of the code that touches the store, validate once, and catch only `ValueError`. Page: read `time_limited`, sources and the near-miss object, and delete the dead branches the review named:
   - the "check" status label, which was always overridden;
   - the handler for a 409 response, which the server never sends;
   - the fallback that matched people by name;
   - the branch for an empty findings list, which cannot happen.
4. Rebuild the shipped store and run the full suite.
