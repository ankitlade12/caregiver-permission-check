# 02: Decide how the graph carries the rules

**What to build:** A reviewed design that moves every task-specific rule out of code and into the graph. It covers who can grant each permission, which rows apply under Frank's recorded capacity, several sources per permission, and a near-miss that always gives the same answer for the same graph.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] A design note covers the data shape, the query and payload changes, and how the shipped store is rebuilt.
- [ ] Fresh-context EGM reviewers have critiqued it, and every finding is fixed or contested in writing.
- [ ] An ADR records the decision.
- [ ] GLOSSARY.md defines the finding codes, statuses, row kinds, durations and grant kinds.
