# Caregiver Permission Check

When Maya is away, can her sister Elena call Medicare for their father, Frank? Can she manage his Social Security payments? This local app answers that for ten federal tasks. It follows each task through a graph to the permission the agency requires, the family record that grants it, the person the record names, and the official source for the rule.

Frank, Maya, Elena and every record are fictional. The app applies each agency's published rule to the family's own records. It is legal information, not legal advice: confirm individual circumstances with the agency. The demo judges every date against a fixed day, **November 30, 2026**, so the walkthrough always gives the same answers.

## How it uses Relate

[Relate](https://github.com/relatedb/relate) is an embedded graph database that runs Cypher queries. The answer to "who can do this task?" is a path:

**task → required permission → family record → named person → official source**

Relate stores that path as nodes and relationships and checks it in one query. Most of what matters lives on that path:

- whether the person is available;
- whether the record has started, ended or been revoked;
- whether it covers the right matter and tax year;
- who can grant the permission (Frank by signing, or the agency by appointing).

The rules are data in the graph too: each permission carries its own checks, time limit and sources. You can query them in Relate without reading any application code. The app has no LLM, needs no API key, and always gives the same answer for the same records.

**Storage mode: a single file.** Relate keeps the whole graph in one `.rl` file, and the repository ships it as `data/family.rl`, so anyone can open exactly the store the app uses, with no build or import step. The app saves edits to a working copy of that file, so they survive restarts, and **Reset demo** just copies the shipped file back.

## Run locally

Use uv on macOS or Linux. From this directory:

```sh
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m app.server
```

Open [the family binder](http://127.0.0.1:8080), the app's one page. On first launch the app copies the shipped graph, `data/family.rl`, to a working copy, `.demo/family.rl`. The page edits only the working copy, and **Reset demo** copies the shipped graph over it again. No account, API key or model service is needed.

Options: `--port 8090` picks another local port, and `--store /path/to/demo.rl` uses a different working copy. The server listens only on this machine (127.0.0.1).

If the server reports that the working copy "does not match the current demo", the copy was made before the graph's structure last changed. Stop the server and run `.venv/bin/python -m app.server reset` to replace it with the shipped records.

[Watch the 66-second narrated walkthrough](demo/walkthrough.mp4).

## What the page shows

Each task row shows one of three **statuses**. The coverage line counts only current tasks.

| Status | When | Example |
|---|---|---|
| **Covered in your records** | An available person holds a current record that passes every check for the task. | Elena's Medicare authorization covers the 1-800-MEDICARE call. |
| **Check with the agency** | No record covers the task, but one comes close: it has ended, or its dates, scope or qualification are unclear, or two forms conflict. Only the agency knows what it holds on file. | Elena's authorization ended November 23, so the Medicare call reads "Check with Medicare". |
| **No one in your records** | No available person holds a record that could cover the task. | Maya is the SSA payee, and Maya is away. |

The page says "in your records" because it knows only what the family recorded, not what the agency has on file.

Two tasks are not counted as current:

- **Planning record:** a preference for the future, such as Frank's SSA advance designation. It is not a permission to act now.
- **Scenario:** a task that applies only if Frank's recorded capacity changes, such as IRS representation after he can no longer sign.

Every task that is not covered also shows:

- **Who can grant it:** whether Frank can still sign a new form, or only the agency can appoint someone. A family document cannot replace an SSA payee or a VA fiduciary appointment.
- **Next step:** what to ask the agency.
- **Near-miss**, when one applies: a record the family might mistake for the one needed. Elena's SSA advance designation looks like permission to manage Frank's payments, but SSA must still appoint a payee.

**Why?** opens the full path for any task, from the task to its sources. It marks the record where the chain breaks, and each record that grants the task's permission has an **Edit this record** button.

## Try the family handoff

1. Start with both daughters available. All eight current tasks are covered.
2. Under **Who's available?**, switch Maya off. SSA payments and VA payments change to "No one in your records", and the page marks both tasks as changed. The Medicare call stays covered through Elena.
3. Open **Why?** on SSA payments. Maya's payee notice is the record where the chain breaks. Elena's advance designation appears as a near-miss: SSA must still appoint a payee.
4. Open **Why?** on the Medicare call and choose **Edit this record**. Set the end date to November 23, 2026, which is before the evaluation day, and save. The call changes to "Check with Medicare". SSA payments stays a gap.
5. Stop the server with Ctrl-C. Inspect the same edited store with either command below. Start the server again to carry on, or use **Reset demo** to start over.

```sh
.venv/bin/python -m app.server inspect
relate query --database .demo/family.rl --read-only --json < graph/queries.cypher
```

`inspect` prints the same data the page receives. The second command runs the coverage query on its own. It needs the optional [Relate 1.4.0 command-line tool](https://github.com/relatedb/relate/releases/tag/v1.4.0) and prints the raw rows the app turns into sentences. To let an MCP client read the graph, run `relate serve --database .demo/family.rl --mcp stdio --read-only`. Stop the app server first, because the app keeps the store open, and locked, while it runs.

## Expected results

Cells shorten the badges on the page:

- **Covered** is "Covered in your records".
- **No one** is "No one in your records".
- **Preference recorded** is "Preference in your records".
- **Scenario covered** is "Scenario: covered in your records".

| Task | Starting records | Maya away | Medicare record ended |
|---|---|---|---|
| SSA monthly payments | Covered | No one | No one |
| SSA future payee preference · planning | Preference recorded | Preference recorded | Preference recorded |
| SSA appeal representation | Covered | Covered | Covered |
| Medicare claims call | Covered | Covered | Check with Medicare |
| VA claim information | Covered | Covered | Covered |
| VA claim representation | Covered | Covered | Covered |
| VA benefit payments | Covered | No one | No one |
| IRS tax information | Covered | Covered | Covered |
| IRS representation while capable | Covered | Covered | Covered |
| IRS representation if capacity is lost · scenario | Scenario covered | Scenario covered | Scenario covered |
| **Current tasks covered** | **8 of 8** | **6 of 8** | **5 of 8** |

A test replays this table step by step, so the suite fails if any status changes.

## How it decides

The **coverage query**, [graph/queries.cypher](graph/queries.cypher), makes every coverage decision. For each task it checks every record that grants the required permission against the evaluation day: start date, availability, status, scope, tax period and the permission's own checks. Each record gets a finding, such as "valid", "unavailable" or "ended". The task's status comes from the best finding, and the query also returns who can grant the permission.

The Python store, [app/store.py](app/store.py), only turns those findings into sentences. The page, and `inspect`, show what the store returns. The [near-miss query](graph/near_miss.cypher) finds commonly confused permission pairs, such as the SSA designation and the SSA appointment. The store shows one only on a task with no coverage, and only for a record that would otherwise be valid.

The [seed](graph/seed.cypher) builds the shipped graph from scratch: four agencies, the family, ten tasks with their rules and sources, and the family's records. `data/family.rl` is the seed's output, committed so the app needs no build step. To change a rule, edit the seed, rebuild the shipped graph with the commands below, and commit both files. A test fails whenever the two disagree.

The store refuses to open a graph missing the rule data the query relies on, and names what is missing. [GLOSSARY.md](GLOSSARY.md) defines the terms, and [docs/adr/0001](docs/adr/0001-rules-live-in-the-graph.md) records why the rules live in the graph.

Rebuild a store from the seed, inspect it and run the tests:

```sh
store="$(mktemp -d)/rebuilt.rl"
.venv/bin/python -m app.server seed --store "$store"
.venv/bin/python -m app.server inspect --store "$store"
.venv/bin/python -m unittest discover -s tests -v
```

`seed` refuses to overwrite an existing file, so each rebuild uses a new temporary path. After changing the seed, stop the app, make that rebuild the shipped graph and refresh your working copy, then run the tests again:

```sh
mv "$store" data/family.rl
.venv/bin/python -m app.server reset
```

The tests run offline in under two seconds and need no model, key or network.

## Tools and authorship

The app uses the Relate Python binding 1.4.0, the Python standard library, HTML, CSS and JavaScript.

AI coding assistants did a significant share of the work. Codex and Claude Code both assisted with the engineering review, implementation, tests and walkthrough. Development also used Matt Pocock's engineering skills, EGM, UB Mode, Impeccable, Headroom and TokenEconomizer.

Browser checks use Playwright. The video is screen captures of the running app with macOS synthesized narration, put together with FFmpeg. [demo/record_walkthrough.py](demo/record_walkthrough.py) re-records it; it is optional and needs macOS, FFmpeg and Playwright. Where each rule comes from, and its scope, is recorded in the [engineering review](reviews/consolidated_review_report.md).

## Publishing

[scripts/publish.sh](scripts/publish.sh) walks the team through publishing the entry. It checks what would become public, fast-forwards main, creates the public repository with the `relate` topic or makes an existing private one public, links the uploaded video, and gives the Devpost details. It asks before every step that publishes anything.
