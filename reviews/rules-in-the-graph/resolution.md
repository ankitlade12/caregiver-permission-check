# Stage 5 resolution: rules in the graph

November 30, 2026. This records how each finding in [zoom_out_report.md](zoom_out_report.md) was resolved. The report covers the EGM Initial Zoom Out review of `docs/design/rules-in-the-graph.md`, run by fresh-context `egm-zoom-out` and `egm-inventive-catalyst` reviewers. Tickets 03 and 04 were built against the draft while the review ran, so the fixes below change both the design note and the code.

| # | Severity | Finding | Resolution |
|---|---|---|---|
| 1 | Major | Missing rule data passes silently | **Fixed.** The store checks the graph's shape when it seeds a graph and when it opens one:<br>• Every authority must have `checks` and `time_limited`, exactly one `GRANTED_BY` and exactly one primary source.<br>• Every task must have one `REQUIRES` and one `AT`.<br>• There must be one subject, with a recorded capacity.<br>If any check fails, seeding stops, or the store refuses to open and names what is missing. End dates are allowed only when `time_limited` is true. Test: `test_store_refuses_a_graph_missing_its_rules`. |
| 2 | Major | Old working copies are never upgraded | **Fixed.** The shape check refuses an outdated working copy and tells the user to run the new `app.server reset` command. Test: `test_outdated_copy_is_refused_until_reset`. **Contested:** stamping each graph with a seed hash. It would wipe demo edits after wording-only changes, a liability the reviewer itself listed. |
| 3 | Major | "Only" claims are fixed per fix code | **Fixed:** the IRS incapacity sentence now reads "this route needs a document Frank signed earlier", with no claim of exclusivity. The test asserts that the word "only" is absent. **Contested:** an `exclusive` flag on `GRANTED_BY`. The two exclusive sentences rest on the cited SSA and VA sources (PRD line 71). Each flag would be a separate legal claim needing its own source. |
| 4 | Major | `GRANTED_BY` duplicates facts the graph holds | **Contested, with the reasoning now in Alternatives considered:**<br>• The relationship is the who-can-grant path a judge can query.<br>• For signed permissions it leads to Frank's node, whose recorded capacity the sentence reads.<br>• It replaced the unread `origin` label rather than adding one. |
| 5 | Major | Capacity is worked out, but nothing can change it | **Contested, with the reasoning now in the design note:** the consolidated review and the Spec code review both required the recorded scenario to be read, and ticket 04 requires it. Working it out replaced a stored label. Capacity is a data fact, like availability, and the tests change it the way the family's data would. |
| 6 | Nit | Problem 1 argues from adding tasks | **Fixed.** Problem 1 now cites the divergence that has already happened, and the rules a judge cannot see. |
| 7 | Nit | Step 2 adds fields for cases the product never reaches | **Contested:**<br>• Two holders of the first preference is reachable, and `test_near_miss_names_every_eligible_holder_in_order` covers it.<br>• The record's `agency` field serves ticket 07's grouping. The planned `authority` field was dropped.<br>• `conflict_note` replaced the hard-coded VA sentence. |
| 8 | Nit | Nothing replaces the IRS scenario note | **Fixed in code and in the design note.** The page builds the note from the subject's recorded capacity for any group that holds a scenario row. |
| 9 | Nit | No test covers the payload the page reads | **Fixed** with `test_page_reads_only_fields_the_store_provides`. Browser tests stay out of the suite: the user chose the store, HTTP and command-line seams, and the page is checked by screenshots. |
| 10 | Nit | Dead branches are not named | **Fixed.** The design note names the four branches removed in ticket 04. |

Stages 6 to 9 had not run when this was written. The decision on them is recorded with ticket 02.

## Later stages

The user chose on November 30 to stop at Stage 5. The design was already built, tested and committed, and every Stage 5 finding was fixed or contested in writing. The Matt Pocock two-axis code review of the finished branch, against the spec and the coding standards, takes the place of Stages 6 to 9.
