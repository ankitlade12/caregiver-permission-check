# 02: Decide how the graph carries the rules

**What to build:** A reviewed design that moves every task-specific rule out of code and into the graph. It covers who can grant each permission, which rows apply under Frank's recorded capacity, several sources per permission, and a near-miss that always gives the same answer for the same graph.

**Blocked by:** None (can start immediately)

**Status:** closed

- [x] A design note covers the data shape, the query and payload changes, and how the shipped store is rebuilt.
- [x] Fresh-context EGM reviewers have critiqued it, and every finding is fixed or contested in writing.
- [x] An ADR records the decision.
- [x] GLOSSARY.md defines the finding codes, statuses, row kinds, durations and grant kinds.

## Comments

Closed with "Record the rules design, its review and the decision" and "Refuse graphs missing their rules, and add a reset command". The EGM review ran Stage 5 only, by the user's choice. See reviews/rules-in-the-graph/resolution.md.
