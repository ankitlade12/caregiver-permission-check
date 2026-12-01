# Caregiver Permission Check: PRD

Nov 30, 2026 · @Ankit Hemant Lade

## Summary

Caregiver Permission Check shows a family which of an aging parent's federal tasks each relative has documented permission to handle, and which tasks nobody could handle if the usual caregiver were unavailable. It is our entry for the Relate by Neo4j hackathon, due December 11, 2026 at 8:00 p.m. Chicago time.

The pitch in one sentence: before your family needs a backup, find out which tasks that person has documented permission to handle.

- **Scope:** four federal agencies, ten tasks, one fictional family.
- **Core:** a rules graph in Relate, queried again on every change. No LLM in the core path.
- **Stance:** legal information with a source on every rule. It is not legal advice.

## Problem

Families assume a power of attorney covers everything, but each federal agency runs its own authority system and most ignore that document.

- **Social Security.** SSA does not accept a power of attorney for managing monthly benefits. Only a representative payee that SSA appoints can do it ([SSA guide for payees](https://www.ssa.gov/pubs/EN-05-10076.pdf), [SSA payee FAQ](https://www.ssa.gov/payee/faqrep.htm)).
- **Advance designation is only a preference.** A parent can name up to three people as future payees, but SSA still evaluates them and makes the appointment itself ([SSA advance designation](https://www.ssa.gov/payee/advance_designation.htm)).
- **Medicare.** 1-800-MEDICARE needs a written authorization on form CMS-10106 before it shares information with anyone else, and the form sets how long that lasts ([CMS-10106](https://www.cms.gov/cms10106-authorization-disclose-personal-health-information)).
- **VA.** VA shares benefit information with a third party only under its own form 21-0845, and it keeps one such form on file at a time ([VA Form 21-0845](https://www.va.gov/find-forms/about-form-21-0845/)).
- **IRS.** A taxpayer who has lost capacity cannot sign Form 2848, and an existing one is usually voided at that point. A durable power of attorney can fill the gap only if it meets IRS requirements ([Taxpayer Advocate](https://www.taxpayeradvocate.irs.gov/news/nta-blog/nta-blog-when-to-use-a-durable-power-of-attorney-to-authorize-representation-before-the-irs/2022/10/)).

SSA reports that more than eight million beneficiaries need help managing their payments. Families usually learn these rules during a crisis, when the parent can no longer sign anything and the one relative with authority is unreachable.

## Users and their questions

The primary user is an adult child or spouse who already helps a parent with federal paperwork. The second user is the relative who would step in.

They ask three questions:

1. If I can't help Dad this week, which tasks can my sister take over?
2. Which gaps can Dad still fix by signing something now, and which need an agency to appoint someone?
3. What changes when a record expires or a person becomes unavailable?

## Scope

The build covers four agencies and ten tasks, deep enough that the graph does real work and small enough to finish by December 11.

**In scope**

- Social Security, Medicare, VA and IRS, because their rules are federal and uniform.
- Ten tasks, listed in the rules table below.
- One fictional family with editable records and availability.
- A persistent Relate store that judges can open and query.

**Out of scope**

- Banks, brokerages and state agencies, whose rules vary by institution and state.
- Real family data, accounts, logins or document uploads.
- Any verdict on whether a document is legally valid. The tool reports what the family recorded and what the agency's published rule requires.

## Rules table

Each row becomes one Task node linked to the authority it requires and to its source. Every row's official source was opened and checked on November 30, 2026. The consolidated review records what each source supports.

| # | Agency | Task | Authority required | How it is obtained | Source |
| --- | --- | --- | --- | --- | --- |
| 1 | SSA | Manage monthly benefit payments | Representative payee | SSA appoints after an application. A power of attorney does not count. | [SSA payee FAQ](https://www.ssa.gov/payee/faqrep.htm) |
| 2 | SSA | Be considered first as a future payee | Advance designation | Parent names up to three people while capable. It is a preference, not an appointment. | [SSA advance designation](https://www.ssa.gov/payee/advance_designation.htm) |
| 3 | SSA | Represent the parent in a claim or appeal | Appointed representative (form SSA-1696) | Parent signs. | [SSA appointment of a representative](https://www.ssa.gov/forms/ssa-1696.html) |
| 4 | Medicare | Discuss claims with 1-800-MEDICARE | Authorization on form CMS-10106 | Parent signs. The form sets scope and end date. | [CMS-10106](https://www.cms.gov/cms10106-authorization-disclose-personal-health-information) |
| 5 | VA | Get benefit or claim information | Authorization on VA Form 21-0845 | Veteran signs. One form on file at a time. | [VA Form 21-0845](https://www.va.gov/find-forms/about-form-21-0845/) |
| 6 | VA | Prepare and present a claim | Representative on VA Form 21-22a | Veteran signs. | [38 CFR 14.631](https://www.ecfr.gov/current/title-38/chapter-I/part-14/subject-group-ECFRe2d861683c66a39/section-14.631) |
| 7 | VA | Manage VA benefit payments | VA fiduciary | VA appoints. A financial power of attorney alone is not recognized. | [VA fiduciary selection](https://www.benefits.va.gov/fiduciary/beneficiary.asp) |
| 8 | IRS | Receive the parent's tax information | Form 8821 | Parent signs. | [IRS Form 8821](https://www.irs.gov/forms-pubs/about-form-8821) |
| 9 | IRS | Represent a capable parent | Form 2848 | Parent signs. | [IRS OPR note](https://www.irs.gov/pub/opr-taxpros/durable-poa-in-lieu-of-2848.pdf) |
| 10 | IRS | Represent a parent who has lost capacity | Durable power of attorney that meets IRS requirements, with Form 2848 completed by the agent | Signed earlier, while the parent was capable. | [Taxpayer Advocate](https://www.taxpayeradvocate.irs.gov/news/nta-blog/nta-blog-when-to-use-a-durable-power-of-attorney-to-authorize-representation-before-the-irs/2022/10/) |

Two patterns in this table drive the product. Some authority comes from the parent's signature and so must be arranged while the parent is capable (rows 3, 4, 5, 6, 8, 9). Other authority comes only from an agency's appointment (rows 1 and 7), so no family document can substitute for it.

## Graph model in Relate

A gap is a task whose required authority no available person holds. Every answer the product gives is a path through six kinds of node.

&#91;embedded content: graph model · 6 node types, 5 relationships\]

Read it from the left: a task requires an authority, and a family record grants that authority and names a person. The ISSUED\_BY link from each authority to its agency is left out of the picture.

| Node | What it holds |
| --- | --- |
| Person | Name, role in the family, available or not |
| Task | What needs doing and when |
| Agency | SSA, Medicare, VA or IRS |
| Authority | The kind of permission, and whether it comes from a signature or an agency appointment |
| Record | What the family recorded: type, status, start date, end date, scope |
| Source | Official page, title, date checked |

Relationships: a Task is AT an Agency and REQUIRES an Authority. An Authority is ISSUED\_BY an Agency and CITES a Source. A Record GRANTS an Authority and NAMES a Person.

**Coverage query**, run on every change:

```cypher
MATCH (t:Task)-[:REQUIRES]->(a:Authority)
OPTIONAL MATCH (a)<-[:GRANTS]-(r:Record)-[:NAMES]->(p:Person)
WHERE p.available = true
  AND r.status = 'active'
  AND (r.valid_to IS NULL OR r.valid_to >= $day)
RETURN t.name AS task, collect(p.name) AS can_act
```

**Near miss query**, which finds someone who holds a related permission at the same agency that does not satisfy the task:

```cypher
MATCH (t:Task {id: $task})-[:REQUIRES]->(need:Authority),
      (t)-[:AT]->(ag:Agency)<-[:ISSUED_BY]-(have:Authority),
      (have)<-[:GRANTS]-(r:Record)-[:NAMES]->(p:Person {available: true})
WHERE have <> need
RETURN p.name, have.name AS holds, need.name AS needs
```

The near miss query is the one a flat table cannot answer well. It is how the product can say that Elena is a preferred future payee, and that SSA does not treat that as an appointment.

Relate's repository describes its dialect as Cypher 25 ([relatedb/relate](https://github.com/relatedb/relate)). Both queries need testing against it on the first build day.

## Product behavior

One screen lists the ten tasks, each with a status that is recomputed from the graph whenever the user changes something.

**Three controls**

- **Availability.** Mark any person available or unavailable.
- **Record editor.** Change a record's status, end date or named person.
- **Why?** Open any task to see the path behind its status: task, agency, required authority, the family record, the person and the official source.

**Three statuses**

| Status | Shown when | Example wording |
| --- | --- | --- |
| Covered | An available person holds an active record that grants the required authority | Elena has a recorded authorization that covers this call. |
| Check with the agency | A record exists but has ended, or its scope is unclear | The authorization in your records ended before this call. Check with Medicare. |
| No one in your records | No available person holds the required authority | No available appointed payee in your records. |

When the near miss query returns a result, the task also shows one line explaining it, with the next step and whether the parent can still fix it by signing or an agency must appoint someone.

**Wording rules**

- Always say "in your records". The tool knows what the family entered, not what the agency has on file.
- Never say "denied" or "you are allowed". Absence of a record is not a refusal, and presence is not a legal conclusion.
- Every status links to its source.

## Demo script

The video runs 66 seconds and shows one change producing two different answers, then a second change flipping one of them.

The fictional family: Frank, a veteran in his eighties; Maya, his daughter and usual caregiver, who is his appointed Social Security payee; Elena, his other daughter, who is named on his Medicare authorization and as a preferred future payee.

1. **0:00 to 0:14.** State the problem in one line. Show the ten tasks, with all eight current tasks covered while Maya is available.
2. **0:14 to 0:28.** Mark Maya unavailable. The Medicare call stays covered through Elena. Social Security and VA payments change to "No one in your records", each tagged with the only agency that can appoint someone, and the Social Security task gains the near-miss line about Elena's advance designation.
3. **0:28 to 0:43.** Open Why? on the Social Security task. Show the path, the record where it breaks, the near-miss and the SSA source.
4. **0:43 to 0:55.** From the Medicare task's Why? panel, end Elena's authorization on November 23, a week before the evaluation day. That task changes to "Check with Medicare". Social Security does not move.
5. **0:55 to 1:06.** Stop the app and run the same query against the edited store through the Relate Python binding. Close on the pitch.

Write the script and record a rough cut before the build is finished. Upload to YouTube as public or unlisted so judges need no login.

## Architecture

A small Python app embeds Relate, serves one local page, and ships its graph as a single file in the repository.

- **Storage mode: one `.rl` file.** Relate can keep a graph in memory, in a directory or in a single file ([relatedb.ai](https://relatedb.ai/)). A single file is easy to commit, so judges can inspect exactly the store the app uses. The README must state this choice and the path.
- **Seeding.** A `seed.cypher` script builds the rules graph and the fictional family, so the store can be rebuilt from scratch.
- **App.** Python with the Relate library and a minimal web page. Each control writes to the store and reruns the coverage query.
- **No LLM in the core path.** Results are deterministic, judges need no API key, and the same input always gives the same answer.
- **Agent access as a bonus.** Relate can serve a store over MCP in read only mode, which lets a judge or an agent query the same graph without changing it.

```
caregiver-permission-check/
  README.md
  data/family.rl          # persistent store, fictional data
  graph/seed.cypher       # rules graph and family
  graph/queries.cypher    # coverage, near miss, why
  app/server.py
  app/static/index.html
  tests/test_rules.py     # one test per rule row
```

The Relate Python API still needs confirming from its documentation on day one. The repository shows `relate.connect("./friends")` for opening a store.

## Positioning

We do not claim to be first. We claim one specific capability that the nearest products do not show: applying each agency's own rule to the family's own records.

| Product | What it does | What it leaves open |
| --- | --- | --- |
| [Care Relay](https://clearstoryhealth.com/caregiver-backup-plan) by Clearstory Health | Free questionnaire. Names first and second backups, flags gaps, produces a first hour and first day handoff plan. Families rate whether permissions are current. | Its page does not mention powers of attorney, representative payees or Medicare authorizations, and does not say it applies agency rules. |
| Trustworthy, EverSafe | Store and share family documents, or monitor accounts for unusual activity. | No mapping from a document to what a given agency accepts. |
| Everplans | Lets a person choose which relative sees each record, according to the earlier review. Not rechecked for this PRD. | Same gap as above. |

The judges' gallery has no entry in this space. The closest is VisitFallback, which checks family care plans for conflicts.

## Hackathon rules and judging

The concept complies with the [official rules](https://relate.devpost.com/rules). Status on December 1, 2026: the checked items are done. The rest need the team.

- [x] Project started on or after November 11, 2026. Ours starts November 30. Disclose any reused code or libraries.
- [x] Public GitHub repository with the topic `relate`, kept public and tagged through the winner announcement on December 17. Public since December 1, 2026, at https://github.com/ankitlade12/caregiver-permission-check.
- [x] README covering the use case, how and why we use Relate, the storage mode, setup steps and where the data lives.
- [x] A persistent Relate store in the repository that judges can inspect.
- [x] Working code with Relate actually running.
- [ ] Demo video of at most two minutes, viewable without a login. A 66-second video of the final UI is in demo/walkthrough.mp4. It still needs uploading.
- [x] A statement of the Relate capabilities, third party tools and AI tools used, including any significant AI assistance.
- [x] Fictional data only. The rules say not to use sensitive, regulated or production data.
- [x] Team of one to four, each person on one team only. Check every member against the exclusions for Neo4j staff, government agency staff and their households. The team confirmed on December 1, 2026 that every member is eligible.
- [ ] Submit on Devpost before December 11 at 6:00 p.m. Pacific, which is 8:00 p.m. in Chicago.

| Criterion | Points | How this project earns them |
| --- | --- | --- |
| Relate and connected context | 30 | Every status is a path query. The near miss query needs four hops. The store is a single file anyone can open. |
| Functionality and completeness | 25 | Ten rules, three controls, three statuses, all working on a clean clone. |
| Usefulness | 20 | A family leaves knowing which call to make first. |
| Documentation and reproducibility | 15 | Seed script, one test per rule, no API keys. |
| Creativity | 10 | A legal authority map is an unusual use of a graph for agents. |

## Build plan

Twelve days, with the last two held as buffer so the submission goes in on December 10 or the morning of December 11.

| Dates | Work | Done when |
| --- | --- | --- |
| Nov 30 to Dec 1 | Install Relate. Confirm the Python API and Cypher dialect. Open and link the official page for the four rule rows marked "verify". Create the repository with the `relate` topic. | A hello world query runs against a `.rl` file. |
| Dec 2 to Dec 3 | Write `seed.cypher` for the rules graph and the fictional family. Write the three queries. | One passing test per rule row. |
| Dec 4 to Dec 5 | Build the page: task list, availability control, statuses. | Marking Maya unavailable changes the right two tasks. |
| Dec 6 to Dec 7 | Record editor, Why? view, near miss line. | The full demo script works by hand. |
| Dec 8 | README. Clean clone test on a second machine. Check read only MCP access. | A stranger can run it from the README alone. |
| Dec 9 | Record the video. Test the wording with two or three people. | Video uploaded and viewable without login. |
| Dec 10 | Buffer. Fill in the Devpost entry. | Draft submission saved. |
| Dec 11 | Submit by midday. | Confirmation email received. |

## Risks and open questions

The biggest risk is a wrong rule, because one bad row undermines the whole product.

- **Rule accuracy.** Mitigation: every row links to an official page that someone has opened, with the date checked. Rows without one do not ship.
- **The graph looks too simple.** Mitigation: ten tasks across four agencies, the near miss query, and the two kinds of authority origin give judges real structure to inspect.
- **Relate is three weeks old.** Its API and dialect may surprise us. Mitigation: day one is spent proving the basics before any product work.
- **It reads as legal advice.** Mitigation: the wording rules, a visible notice, and fictional data.
- **Time.** The QNX hackathon runs in parallel. Mitigation: no stretch features until the demo script works end to end.
- **Uniqueness.** No tool we found does this, but a search cannot prove none exists. The pitch claims a capability, not a first.

**Open questions**

- Who is on the team, and does everyone clear the eligibility exclusions?
- Does the app run as a local Python server, or in the browser through WebAssembly so judges install nothing?
- Do we keep the name Caregiver Permission Check?
