# 03: Show who can fix each gap

**What to build:** Every row that is not covered tells the family the next step, and whether Frank can still sign something or an agency must appoint someone. The answer comes from the graph.

**Blocked by:** 01, 02

**Status:** ready-for-agent

- [ ] Every gap and check row shows its next step, not only the row with a near-miss.
- [ ] Permissions an agency appoints (SSA payee, VA fiduciary) say that only the agency can appoint someone.
- [ ] Permissions Frank signs say he can sign a new form while his records show he can sign. Permissions that must be signed in advance say so.
- [ ] The Why? panel and the command-line inspect output give the same answer as the row.
- [ ] Tests cover an appointment gap, a signature gap and the incapacity scenario.
