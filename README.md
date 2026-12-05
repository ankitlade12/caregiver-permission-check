# Caregiver Permission Check

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)
[![Release v0.1.0](https://img.shields.io/badge/Release-v0.1.0-2ea44f)](https://github.com/ankitlade12/caregiver-permission-check/releases/tag/v0.1.0)
[![Relate 1.4.0 · single file](https://img.shields.io/badge/Relate-1.4.0_%C2%B7_single_file-0d2a4a)](https://github.com/relatedb/relate)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](requirements.txt)
[![Demo video](https://img.shields.io/badge/Demo_video-66_s-c4302b)](https://github.com/ankitlade12/caregiver-permission-check/releases/download/v0.1.0/walkthrough.mp4)

Before your family needs a backup, find out who can take over a parent's Medicare, Social Security, VA and IRS tasks: a Relate graph checks the family's records against each agency's own rules, and every answer shows the path it followed.

**Demo video:** [walkthrough.mp4, 66 s](https://github.com/ankitlade12/caregiver-permission-check/releases/download/v0.1.0/walkthrough.mp4) · **The graph:** [`data/family.rl`](data/family.rl) · **Run it:** [three commands](#setup-and-run)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://github.com/ankitlade12/caregiver-permission-check/releases/download/v0.1.0/architecture-dark.png">
  <img src="https://github.com/ankitlade12/caregiver-permission-check/releases/download/v0.1.0/architecture-light.png" alt="Architecture diagram: a caregiver's clicks on the web page in app/static/ send JSON to the HTTP server, app/server.py, inside one Python process. The server calls the store, app/store.py, which runs Cypher on Relate, the embedded graph database in the same process. Relate reads and writes one file, the working copy .demo/family.rl. The store loads its Cypher queries, for coverage and near-misses, from graph/, and the command line's inspect and reset reach the same server. The seed, graph/seed.cypher, builds the shipped store, data/family.rl, and the app copies that file to the working copy." width="100%">
</picture>

<table>
<tr>
<td width="50%" valign="top">
<img src="https://github.com/ankitlade12/caregiver-permission-check/releases/download/v0.1.0/binder.png" alt="The family binder in a browser. The Permission check reads 8 of 8 current tasks covered in your records, the Social Security tasks are each marked Covered in your records, and the Who's available? panel shows Elena and Maya both available." width="100%">
<p><b>The family binder.</b> Ten federal tasks across four agencies. With both daughters available, all eight current tasks are covered.</p>
</td>
<td width="50%" valign="top">
<img src="https://github.com/ankitlade12/caregiver-permission-check/releases/download/v0.1.0/handoff.png" alt="With Maya switched off, the coverage line reads 6 of 8 current tasks covered and names the two tasks not covered. Manage monthly Social Security payments shows No one in your records, tagged Only Social Security can appoint, with Maya is unavailable, a near-miss about Elena's advance designation and the next step." width="100%">
<p><b>Maya is away.</b> Two payment tasks lose coverage, and each says who can grant what's missing: only the agency can appoint someone.</p>
</td>
</tr>
<tr>
<td width="50%" valign="top">
<img src="https://github.com/ankitlade12/caregiver-permission-check/releases/download/v0.1.0/why-path.png" alt="Why? open on Manage monthly Social Security payments: a numbered path from the task, to the SSA-appointed representative payee it requires, to Maya's payee appointment notice marked Doesn't cover this task because Maya is unavailable, a box for the often-confused advance designation naming Elena, and the source, the representative payee FAQ checked November 30, 2026." width="100%">
<p><b>Why?</b> The graph path for one task, marking the record where it breaks, a near-miss, and the agency's own rule.</p>
</td>
<td width="50%" valign="top">
<img src="https://github.com/ankitlade12/caregiver-permission-check/releases/download/v0.1.0/relate-query.png" alt="A terminal card titled Reading the edited Relate store: Python imports relate, connects to family.rl and runs graph/queries.cypher, and a table lists each task's kind and status, with ssa-payments and va-payments a gap and medicare-claims check." width="100%">
<p><b>Relate, directly.</b> The same Cypher query, run on the edited store through Relate's Python binding, gives the statuses the page shows.</p>
</td>
</tr>
</table>

Caregiver Permission Check shows a family which of an aging parent's federal tasks each relative has documented permission to handle, and which tasks no available person could handle if the usual caregiver were away. It covers ten tasks across Social Security, Medicare, VA and the IRS, and runs entirely on your machine, with no account, API key or model.

For each task it follows one path through a Relate graph, **task → required permission → family record → named person → official source**, and answers with one of three statuses. The rules are data in the graph too, so the answer to "who can do this?" is a query anyone can run against the shipped file.

The family, Frank and his daughters Maya and Elena, is fictional. The app applies each agency's published rule; it is legal information, not legal advice, so confirm individual circumstances with the agency. Every date is judged against a fixed evaluation day, **November 30, 2026**, so the walkthrough always gives the same answers.

Caregiver Permission Check is an entry in the Relate by Neo4j hackathon.

## Use case

Families assume one power of attorney covers everything an aging parent needs, but each federal agency runs its own permission system:

- **Social Security** won't accept a power of attorney for managing benefits; it appoints a [representative payee](https://www.ssa.gov/payee/faqrep.htm) itself. An [advance designation](https://www.ssa.gov/payee/advance_designation.htm) only records whom SSA should consider first.
- **Medicare** shares a parent's information only after the parent signs [form CMS-10106](https://www.cms.gov/cms10106-authorization-disclose-personal-health-information) naming the relative, and the form sets how long that lasts.
- **VA** shares claim information with a third party only under [form 21-0845](https://www.va.gov/find-forms/about-form-21-0845/), and keeps one such form on file at a time.
- **The IRS** usually voids a Form 2848 once the taxpayer can no longer sign; a durable power of attorney fills the gap only if it [meets IRS requirements](https://www.taxpayeradvocate.irs.gov/news/nta-blog/nta-blog-when-to-use-a-durable-power-of-attorney-to-authorize-representation-before-the-irs/2022/10/).

Families tend to learn these rules in a crisis, when the parent can no longer sign anything and the one relative with authority is unreachable. Caregiver Permission Check is for the adult child or spouse who already handles a parent's federal paperwork, and for the relative who would step in. It answers three questions:

1. If I can't help Dad this week, which tasks can my sister take over?
2. Which gaps can Dad still close by signing something now, and which need an agency to appoint someone?
3. What changes when a record expires or a person becomes unavailable?

## Try the family handoff

Start the app with the three commands in [Setup and run](#setup-and-run), then open [127.0.0.1:8080](http://127.0.0.1:8080).

1. Start with both daughters available. All eight current tasks are covered.
2. Under **Who's available?**, switch Maya off. SSA payments and VA payments change to "No one in your records", and the page marks both tasks as changed. The Medicare call stays covered through Elena.
3. Open **Why?** on SSA payments. Maya's payee notice is the record where the chain breaks. Elena's advance designation appears as a near-miss: SSA must still appoint a payee.
4. Open **Why?** on the Medicare call and choose **Edit this record**. Set the end date to November 23, 2026, which is before the evaluation day, and save. The call changes to "Check with Medicare". SSA payments stays a gap.
5. Stop the server with Ctrl-C and run `.venv/bin/python -m app.server inspect`: it prints the same data the page receives, read from the edited store. Start the server again to carry on, or use **Reset demo** to start over.

What to look at along the way: the status on each task, the tag under it saying who can grant what's missing, the next step, the near-miss, the **Why?** path, and **How to read this page**, which defines each status.

## How it works

Each task shows one of three **statuses**. The coverage line counts only current tasks.

| Status | When | Example |
|---|---|---|
| **Covered in your records** | An available person holds a current record that passes every check for the task. | Elena's Medicare authorization covers the 1-800-MEDICARE call. |
| **Check with the agency** | No record covers the task, but one comes close: it has ended, or its dates, scope or qualification are unclear, or two forms conflict. Only the agency knows what it holds on file. | Elena's authorization ended November 23, so the Medicare call reads "Check with Medicare". |
| **No one in your records** | No available person holds a record that could cover the task. | Maya is the SSA payee, and Maya is away. |

The page says "in your records" because it knows only what the family recorded, not what the agency has on file. Two tasks are not counted as current: a **planning record**, such as Frank's SSA advance designation, is a preference for the future rather than a permission to act now; and a **scenario**, such as IRS representation after Frank can no longer sign, applies only if his recorded capacity changes.

Every task that is not covered also shows:

- **Who can grant it:** whether Frank can still sign a new form, or only the agency can appoint someone. A family document cannot replace an SSA payee or a VA fiduciary appointment.
- **Next step:** what to ask the agency.
- **Near-miss**, when one applies: a record the family might mistake for the one needed. Elena's SSA advance designation looks like permission to manage Frank's payments, but SSA must still appoint a payee.

**Why?** opens the full path for any task, from the task to its sources. It marks the record where the chain breaks, and each record that grants the task's permission has an **Edit this record** button.

The **coverage query**, [graph/queries.cypher](graph/queries.cypher), makes every decision. For each task it checks every record that grants the required permission against the evaluation day: start date, availability, status, scope, tax period and the permission's own checks. Each record gets a finding, such as "valid", "unavailable" or "ended"; the task's status comes from the best finding, and the query also returns who can grant the permission. The store, [app/store.py](app/store.py), only turns those findings into sentences. The [near-miss query](graph/near_miss.cypher) finds commonly confused permission pairs, and the store shows one only on a task with no coverage, for a record that would otherwise be valid.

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

Relate runs inside the app's own Python process, through its Python binding 1.4.0. The two queries use optional path matches, list predicates, label tests and `COLLECT` subqueries, and the store refuses to open a graph that is missing the rule data they rely on, naming what is missing.

### The graph

The shipped store holds 51 nodes: 10 tasks, 10 permissions (`Authority`), 10 family records, 3 people, 4 agencies and 14 official sources.

```mermaid
flowchart LR
  task["Task · 10<br/>rank, planning, applies when"] -->|AT| agency["Agency · 4"]
  task -->|REQUIRES| authority["Authority · 10<br/>checks, time limit"]
  authority -->|ISSUED_BY| agency
  authority -->|"GRANTED_BY (appoints)"| agency
  authority -->|"GRANTED_BY (signs)"| person["Person · 3<br/>availability, capacity"]
  authority -->|CITES| source["Source · 14<br/>official page, checked date"]
  authority -.->|CONFUSED_WITH| other["another Authority"]
  record["Record · 10<br/>status, dates, matter"] -->|GRANTS| authority
  record -->|NAMES| person
```

### See the graph

These open the shipped store read-only, so they work while the app is running and change nothing. List every relationship pattern in the graph:

```sh
.venv/bin/python - <<'PY'
import relate
db = relate.connect("data/family.rl", read_only=True)
query = """MATCH (a)-[r]->(b)
RETURN labels(a)[0] AS from_label, type(r) AS relationship, labels(b)[0] AS to_label, count(*) AS n
ORDER BY relationship, from_label"""
for row in db.execute(query).data():
    print(f'({row["from_label"]})-[:{row["relationship"]}]->({row["to_label"]})  {row["n"]}')
PY
```

Run the coverage query itself and print each task's status:

```sh
.venv/bin/python - <<'PY'
import relate
db = relate.connect("data/family.rl", read_only=True)
for row in db.execute(open("graph/queries.cypher").read()).data():
    print(f'{row["id"]:<16} {row["kind"]:<9} {row["status"]}')
PY
```

To read your edited working copy instead, stop the app and use `.demo/family.rl`.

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

## Setup and run

Use [uv](https://docs.astral.sh/uv/) on macOS or Linux. From the repository root:

```sh
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m app.server
```

Open [127.0.0.1:8080](http://127.0.0.1:8080), the app's one page. On first launch the app copies the shipped graph to a working copy and edits only that; **Reset demo** copies the shipped graph over it again. `--port 8090` picks another local port, and `--store /path/to/demo.rl` uses a different working copy. The server listens only on this machine (127.0.0.1).

If the server reports that the working copy "does not match the current demo", the copy was made before the graph's structure last changed. Stop the server and run `.venv/bin/python -m app.server reset` to replace it with the shipped records.

Run the tests. They run offline in under two seconds and need no model, key or network:

```sh
.venv/bin/python -m unittest discover -s tests -v
```

Rebuild a store from the seed and inspect it:

```sh
store="$(mktemp -d)/rebuilt.rl"
.venv/bin/python -m app.server seed --store "$store"
.venv/bin/python -m app.server inspect --store "$store"
```

`seed` refuses to overwrite an existing file, so each rebuild uses a new temporary path. To change a rule, edit the seed, stop the app, make the rebuild the shipped graph and refresh your working copy, then run the tests again; a test fails whenever the seed and the shipped graph disagree:

```sh
mv "$store" data/family.rl
.venv/bin/python -m app.server reset
```

## Where data lives

- **`data/family.rl`**, the shipped store: the whole graph in one Relate file, committed so the app needs no build step. The app never edits it.
- **`.demo/family.rl`**, the working copy: created on first launch and ignored by git. The page's edits and availability changes are saved here, and **Reset demo** replaces it with the shipped store.
- **`graph/seed.cypher`** builds the shipped store from scratch: four agencies, the family, ten tasks with their rules and sources, and the family's records.
- **`graph/queries.cypher`** and **`graph/near_miss.cypher`** are the two queries the app runs.

Every record is fictional. Each rule's sources are `Source` nodes in the graph, official agency pages with the date each was checked.

## Repository layout

- `app/server.py`: the local HTTP server and the command line: serve, `inspect`, `seed` and `reset`.
- `app/store.py`: opens the graph, checks its shape, runs the queries, turns findings into sentences and validates edits.
- `app/static/`: the page, in HTML, CSS and JavaScript with no framework.
- `graph/`: the seed and the two Cypher queries.
- `data/family.rl`: the shipped store.
- `tests/`: 60 offline tests covering the rules, the HTTP boundary, the command line and the walkthrough above.

## Tools and authorship

The app uses the Relate Python binding 1.4.0, the Python standard library, HTML, CSS and JavaScript.

AI coding assistants did a significant share of the work. Codex and Claude Code both assisted with the engineering review, implementation, tests and walkthrough. Development also used Matt Pocock's engineering skills, EGM, UB Mode, Impeccable, Headroom and TokenEconomizer.

Browser checks use Playwright. The demo video is screen captures of the running app with macOS synthesized narration, put together with FFmpeg.

## License

Apache License 2.0. See [LICENSE](LICENSE).

The architecture diagram was drawn with [stack-diagram](https://github.com/caru-ini/stack-diagram), with logos from [svgl](https://svgl.app), the Relate icon from [Relate's brand assets](https://github.com/relatedb/relate-web/tree/main/assets) and icons from [Lucide](https://lucide.dev). The Python, HTML5 and Relate logos are trademarks of their owners, and showing them implies no endorsement.
