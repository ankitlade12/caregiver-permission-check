# 11: Explain the product in the README and close out the PRD

**What to build:** A judge reading only the README can run the demo, predict every status, and see why the project uses Relate. The PRD reflects what is built.

**Blocked by:** 04, 10

**Status:** closed

- [x] The README names Relate's single-file storage mode and says why the project uses Relate.
- [x] The README defines each status and badge, the near-miss and the who-can-fix line, and names one owner for coverage decisions.
- [x] The README explains how the seed and the shipped store relate, and its rebuild command works on a second run.
- [x] The expected-results table matches what the UI shows.
- [x] Every Major finding in the README comprehension review is resolved.
- [x] The PRD checklist and its "verify" rows reflect what is done.
- [x] GLOSSARY.md matches the shipped vocabulary.

## Comments

Closed by the commit "Explain the product in the README and close out the PRD". All four Major findings from the README comprehension review are resolved:
- "What the page shows" defines the statuses, row kinds, who-can-grant line and near-miss.
- "How it decides" names the coverage query as the one place coverage is decided.
- "How it decides" also explains how the seed and the shipped store relate.
- The rebuild uses a fresh temporary path, verified twice in zsh and once in sh.

By the user's choice, the AI disclosure names both Codex and Claude Code. The relate CLI commands were not rerun: the CLI is not installed on this machine.
