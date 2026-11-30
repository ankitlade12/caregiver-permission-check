# 07: Edit a record from its task

**What to build:** Each piece of evidence can be edited from its row. The editor opens on that record, shows its start date and offers only the choices that record allows.

**Blocked by:** 04

**Status:** closed

- [x] "Edit this record" opens the editor with that record selected.
- [x] The record options are grouped by agency and show the named person.
- [x] The start date is visible, and the end date cannot be set before it. Records that have no time limit offer no end date, a rule read from the payload rather than from record identifiers.
- [x] Error messages clear as the user corrects the field.

## Comments

Closed by the commit "Edit a record from its task". Driven end to end in headless Chromium: the editor opens on the chosen record, the form blocks an end date before the start, errors clear on input, and focus returns to the re-rendered button after saving.
