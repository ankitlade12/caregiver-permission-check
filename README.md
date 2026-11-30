# Caregiver Permission Check

When Maya is away, can her sister Elena call Medicare for their father? Can she manage his Social Security payments? This local demo follows each task through a Relate graph to the required authority, the family's recorded evidence, an available person and the agency source.

Frank, Maya, Elena and all records are fictional. The app presents legal information about the documented pathways in this example. Confirm individual circumstances with the relevant agency. The demo uses a fixed evaluation date of **November 30, 2026** so the walkthrough remains repeatable.

## Run locally

Use uv on macOS or Linux. From this directory:

```sh
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m app.server
```

Open [the family binder](http://127.0.0.1:8080). The first launch copies the shipped graph from `data/family.rl` into `.demo/family.rl`. Edits persist there. **Reset demo** restores the starting fictional records. Use `--port 8090` to choose another local port or `--store /path/to/demo.rl` for a separate working copy. No account, API key or model service is required.

[Watch the 90-second narrated walkthrough](demo/walkthrough.mp4).

## Try the family handoff

1. Start with both daughters available. Eight current tasks have coverage. A separate SSA preference and a hypothetical IRS incapacity scenario bring the total to ten rows.
2. Mark Maya unavailable. The SSA and VA payment tasks lose their appointed holder. The Medicare claims call stays covered through Elena.
3. Open the explanation for SSA payments. Elena appears in Frank’s recorded preferences for a future payee. SSA makes the appointment. Follow the official source to see that distinction.
4. In **Edit records**, select Elena’s Medicare authorization and set its end date to November 23, 2026. Save. Medicare now asks for an agency check, while the SSA payment gap persists.
5. Stop the server with Ctrl-C. Inspect the exact same edited store with either command below. Start the app again to resume, or use **Reset demo** to repeat.

```sh
.venv/bin/python -m app.server inspect
relate query --database .demo/family.rl --read-only --json < graph/queries.cypher
```

The second command uses the optional [Relate 1.4.0 native CLI](https://github.com/relatedb/relate/releases/tag/v1.4.0). It runs the same coverage and evidence query as the app. For a read-only MCP client, use `relate serve --database .demo/family.rl --mcp stdio --read-only` with the UI closed. The HTTP app only binds to loopback.

## Expected results

The table gives the expected results after each step on the shipped graph. The two noncurrent rows remain visible and are excluded from the current-task total.

| Task | Starting records | Maya away | Medicare record ended |
|---|---|---|---|
| SSA monthly payments | Covered | Gap | Gap |
| SSA future payee preference · planning | Recorded | Recorded | Recorded |
| SSA appeal representation | Covered | Covered | Covered |
| Medicare claims call | Covered | Covered | Check with Medicare |
| VA claim information | Covered | Covered | Covered |
| VA claim representation | Covered | Covered | Covered |
| VA benefit payments | Covered | Gap | Gap |
| IRS tax information | Covered | Covered | Covered |
| IRS representation while capable | Covered | Covered | Covered |
| IRS representation if capacity is lost · hypothetical | Covered in scenario | Covered in scenario | Covered in scenario |

## Graph and tests

Each task belongs to an agency and requires a specific authority. The authority cites its source. Each record grants an authority and names its holder. The app checks availability, status, effective dates, scope and applicable qualifications, keeping rejected evidence for the explanation. A sourced relationship between the SSA preference and appointment supports the near-miss message.

The [fixture](graph/seed.cypher) defines the four agencies, family and ten rules. The [coverage query](graph/queries.cypher) returns each status and supporting evidence. The [near-miss query](graph/near_miss.cypher) returns candidates for the specific pair a family might confuse. The app uses the coverage findings to suppress stale candidates and shows the explanation only for a gap. The evaluator can read records with multiple named recipients. The editor handles the single-recipient records supplied in the demo. Runtime changes update the embedded Relate database and rerun the queries.

Rebuild in a **new** location and run the tests from the project root:

```sh
.venv/bin/python -m app.server seed --store .demo/rebuilt.rl
.venv/bin/python -m app.server inspect --store .demo/rebuilt.rl
.venv/bin/python -m unittest discover -s tests -v
```

## Tools and authorship

The application uses the Relate Python binding 1.4.0, the Python standard library, HTML, CSS and JavaScript. Codex assisted with the engineering review, implementation, tests and walkthrough. Development used Matt Pocock’s engineering skills, EGM, UB Mode, Impeccable, Headroom and TokenEconomizer. Browser verification uses Playwright. The local video uses screen captures of the running app, macOS synthesized narration and FFmpeg. The rule sources and their scope are documented in the [engineering review](reviews/consolidated_review_report.md).
