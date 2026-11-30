# 03: Show who can fix each gap

**What to build:** Every row that is not covered tells the family the next step, and whether Frank can still sign something or an agency must appoint someone. The answer comes from the graph.

**Blocked by:** 01, 02

**Status:** closed

- [x] Every gap and check row shows its next step, not only the row with a near-miss.
- [x] Permissions an agency appoints (SSA payee, VA fiduciary) say that only the agency can appoint someone.
- [x] Permissions Frank signs say he can sign a new form while his records show he can sign. Permissions that must be signed in advance say so.
- [x] The Why? panel and the command-line inspect output give the same answer as the row.
- [x] Tests cover an appointment gap, a signature gap and the incapacity scenario.

## Comments

Closed by the commit "Show who can fix each gap". Built test-first against the draft design in ticket 02 while its EGM review was still running. Any review finding that changes the data shape lands as a separate follow-up commit. The rendered rows and Why? panel were checked in headless Chromium with Maya unavailable.
