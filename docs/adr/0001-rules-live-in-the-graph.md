# Rules live in the graph

The facts were already in the graph, but which rule applied to which task was decided in code, keyed to task and record identifiers in the Cypher, the Python and the page. The copies had started to disagree. We moved every task-specific rule onto the node or relationship it describes, and the queries now read it there:
- the checks a record must pass, a time-limit flag and a conflict note on each authority;
- a rank on the task that asks about one;
- who can grant each permission, through a `GRANTED_BY` relationship to the subject or the agency.

The store refuses any graph in which an authority lacks this data or lists a check the queries do not know. A rank is optional, so the store cannot tell a missing one from none. A judge can now query the rules in Relate, and no code names a specific task.

## Considered options

- **Keep the rules in code, keyed by identifier.** Rejected: three copies of each decision had already drifted apart.
- **A `grant` property, reusing `ISSUED_BY` for agency appointments.** It is simpler, but who can grant a permission would then not be a path. The subject's recorded capacity, which the who-can-grant sentence reads, sits on the subject's node at the end of that path.
- **Rule nodes (`(:Authority)-[:NEEDS]->(:Check)`).** No question walks from one check to another, so a list property is enough.

## Consequences

Every schema change must keep the shape check, the seed and the shipped store in agreement, and working copies made before the change must be reset. Details: `docs/design/rules-in-the-graph.md` and its Stage 5 resolution.
