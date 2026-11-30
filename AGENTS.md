# Project workflow

For this project, use Matt Pocock’s engineering skills for implementation, TDD and review. Use the PRD and its consolidated review as the product specification. Apply EGM to substantial design changes, Impeccable to interface work, and UB Mode to code changes. Headroom and TokenEconomizer are development tools. Keep coverage deterministic and runnable without an LLM or API key.

Run the behavioral suite with `.venv/bin/python -m unittest discover -s tests -v`. Make demo edits on a working copy of the graph. Keep the shipped fixture and seed in agreement.

## Agent skills

### Issue tracker

Issues live as local markdown files under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default role names: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.
