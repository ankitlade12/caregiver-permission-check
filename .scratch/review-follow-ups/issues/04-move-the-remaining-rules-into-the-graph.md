# 04: Move the remaining rules into the graph

**What to build:** Statuses and messages come only from graph data. No task, record or authority identifier is hard-coded in the queries, the Python or the page, and the same graph always gives the same message.

**Blocked by:** 02, 03

**Status:** closed

- [x] The qualification, document-bundle, preference-rank, one-form-on-file and no-time-limit rules are graph data that the queries read.
- [x] Whether a row is current or a scenario follows Frank's recorded capacity.
- [x] The near-miss names every eligible holder in a fixed order, and its wording and link come from the graph.
- [x] A permission can cite several official sources, and all of them reach the Why? panel. The VA representation row cites the approved eCFR pages.
- [x] The server refuses to make a dated record open-ended without explicit confirmation.
- [x] Values are validated once. Unexpected errors are no longer reported as bad requests. The dead code named in the review is gone.
- [x] The shipped store is rebuilt from the seed, and the agreement test passes.

## Comments

Closed by the commit "Move the remaining rules into the graph". Built test-first against the draft design while its EGM review was still running. Review findings that change the data shape land as separate follow-up commits. The new page paths were checked in headless Chromium: several sources in Why?, near-miss link text from the graph, the scenario note, and the editor's no-end-date rule.
