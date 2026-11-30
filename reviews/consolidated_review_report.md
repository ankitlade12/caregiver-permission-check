# Caregiver Permission Check engineering review

November 30, 2026 · Decision requested: approve the status rules and demo fixture before implementing the ten rows.

The SSA and Medicare comparison can carry the demo. The single-file Relate spike succeeded. The sample queries, however, can tell a family that someone has permission on the strength of a record that has yet to take effect. Fix the evaluation contract first.

## What ran

Using Python 3.11 and relate-db 1.4.0, I created a named node in a temporary .rl file, closed the database, reopened the file and read the node back. Both Cypher examples copied directly from the PRD executed with bound parameters. The following are actual observed results on a small fictional graph with a check date of 2026-11-30.

| Setup | Actual result | Consequence |
|---|---|---|
| No matching payee appointment | Pay task returned with an empty list | The task survives the optional match. The list alone cannot explain the gap. |
| Elena has a different SSA authority with an end date in 2025 | Near miss returned Elena as holding the preference | An unrelated or stale record can produce present-tense advice. This was a synthetic query fixture. SSA designations themselves do not expire with time. |
| Elena has an active matching record starting in 2027 with unknown scope | Coverage returned Elena | Both the date and the scope need evaluation before a name reaches the covered list. |

The app, CLI handoff, concurrent access, read-only MCP, seed rebuild and second-machine installation still require testing. The baseline workspace contained two Markdown files. Headroom 0.45.0 confirmed that inventory. Headroom Doctor reported no active Codex proxy routing in this session. TokenEconomizer reported zero completed repository sessions. No project savings measurement is available.

## Proposed behavior for approval

Evaluate applicability first. Label the two IRS situations explicitly and describe advance designation as a planning record. Keep ten visible rows. Count only tasks applicable to the stated fictional situation in the headline. Record the scenario as a fixture fact. Inferring capacity from age or caregiver availability would produce misleading results.

For each applicable task, retain the required authority, source and all matching family records, even where there is no eligible holder. Use this proposed precedence for the list, the Why panel and the CLI.

| Evidence on the selected day | Result | What Why should show |
|---|---|---|
| Available named person, active record, effective dates and matching matter | Covered in your records | Names and records supporting coverage. A second expired record does not cancel an independent valid one. |
| No qualifying record, but a relevant available person's record has ended or its applicability is unclear | Check with the agency | The specific end date, missing information or unresolved conflict and the agency source. |
| Evidence is missing, future-only, revoked, clearly outside scope, or every qualifying holder is unavailable | No one in your records | Explain the specific reason, including the future start date or unavailable holder where applicable. |
| Another recorded permission is commonly confused with the one needed | Supplement the gap explanation | Show only an explicit, sourced pair with relevant current evidence. Begin with SSA designation and appointment. |

Use inclusive start and end dates, a single displayed evaluation day and explicit open-ended versus unknown duration. Store an agency-specific next step for every gap. A changed name in the editor changes the fictional family record only. Use bounded choices for people, dates and status, and reject partial updates. Keep the demo’s shipped baseline intact and direct the final CLI query to the edited working copy after the app releases it.

## Ten-rule evidence check

Each source below was opened or inspected November 30. The table identifies evidence the demo can record. It does not certify an individual document.

| Row | Evidence and acceptance example | Official source |
|---|---|---|
| 1 · SSA payments | Require a recorded SSA appointment. With Maya unavailable, Elena’s designation cannot cover payments. | [SSA payee FAQ](https://www.ssa.gov/payee/faqrep.htm) |
| 2 · SSA planning | Record the order of up to three preferences and distinguish a prior designation from a new one. SSA can retain remaining designees when a payee changes. | [SSA operating instructions, sections H, J and L](https://secure.ssa.gov/apps10/poms.nsf/lnx/0200502085) |
| 3 · SSA claim | Record a qualified representative’s written appointment for the case. SSA describes a signed written statement as another route. A payee appointment alone cannot establish claims representation. | [SSA appointment instructions](https://www.ssa.gov/forms/ssa-1696.html) |
| 4 · Medicare claims call | Check the named recipient, claims scope, start date and duration. The form allows multiple recipients and a documented personal representative may sign. Limit the demo to the chosen example. | [CMS-10106, pages 2–3](https://www.cms.gov/cms10106-authorization-disclose-personal-health-information) |
| 5 · VA information | Model the named recipient and selected information. Two apparently current versions should trigger a check about which is on file. | [VA Form 21-0845](https://www.va.gov/forms/21-0845/), [form instructions](https://www.vba.va.gov/pubs/forms/VBA-21-0845-ARE.pdf) |
| 6 · VA claim | State which path the fictional representative qualifies under. If using one-time assistance, record the specific claim and required no-fee statement. A relative’s name and the veteran’s signature alone are insufficient evidence. | [VA representation rule](https://www.ecfr.gov/current/title-38/chapter-I/part-14/subject-group-ECFRe2d861683c66a39/section-14.631), [particular-claim rule](https://www.ecfr.gov/current/title-38/chapter-I/part-14/subject-group-ECFRe2d861683c66a39/section-14.630) |
| 7 · VA payments | Require a recorded VA fiduciary appointment. A preferred person still goes through VA selection. Test against a VA information release alone. | [VA fiduciary selection](https://www.benefits.va.gov/fiduciary/beneficiary.asp) |
| 8 · IRS information | Match the named designee, tax matter and period. A disclosure record should only qualify for the covered information request. | [IRS Form 8821](https://www.irs.gov/forms-pubs/about-form-8821) |
| 9 · IRS representation | Record the representative’s qualifying relationship or credentials and the covered matter and period. Test a matching representative with the wrong tax year. | [IRS Form 2848 instructions](https://www.irs.gov/instructions/i2848) |
| 10 · IRS incapacity scenario | Identify the specific durable-POA pathway being modeled, required documentation and representative eligibility. A generic POA or an incomplete bundle needs agency review. Avoid implying this is the only route. | [IRS professional guidance](https://www.irs.gov/pub/opr-taxpros/durable-poa-in-lieu-of-2848.pdf), [corrected Taxpayer Advocate link](https://www.taxpayeradvocate.irs.gov/news/nta-blog/nta-blog-when-to-use-a-durable-power-of-attorney-to-authorize-representation-before-the-irs/2022/10/) |

## Proposed build tickets

These are draft vertical slices using Matt Pocock’s to-tickets workflow. Each slice ends in observable behavior. The project has no configured issue tracker.

1. **Show and explain the SSA backup gap.** No dependencies. Approve the fixture and precedence above. Start the local Python app from the seeded file, switch Maya off and show the missing appointment, Elena’s planning record and the official source. Test the change, reopening the store and restoring a fresh baseline.
2. **Make the Medicare call respond to record edits.** Depends on 1. Elena’s scoped authorization keeps the call covered after Maya is unavailable. Editing its end date to last week shows an agency check. The SSA result stays fixed. Test the start/end boundary, multiple recipients, reassignment and mixed evidence.
3. **Explain VA disclosure, representation and payment.** Depends on 1. Add three fixture-backed rows with Why and source links. Replace a VA disclosure recipient and prove that the replacement cannot grant claims representation or payment authority.
4. **Explain tax disclosure and representation.** Depends on 1. Add the three IRS rows with a specified fictional tax matter and two labeled capacity scenarios. Verify each rule independently, including incomplete durable authority.
5. **Complete the judge’s walkthrough.** Depends on 2–4. Add the SSA claims row, verify all ten expected rows before and after both edits, replay the exact demo twice, compare the CLI with the UI and verify a rebuild gives the same answers. Test keyboard use, mobile and desktop layout, and a clean installation. Document the file paths, version, reset and tool disclosures. Capture the 90-second video after the walkthrough is repeatable.

## Release and positioning

The deadline is December 11 at 8 p.m. Chicago time. The required public GitHub topic is `relate`. Devpost accepts either a working demo link or a video of up to two minutes. The PRD selects video. A public repo, release evidence, demo and submission remain outstanding. A human team member needs to confirm eligibility and rights to included material. Keep all examples fictional. [Official rules, sections 2–5](https://relate.devpost.com/rules)

Pitch the demonstrated difference: after Maya becomes unavailable, the family can see exactly why Elena can discuss a Medicare claim and why managing SSA payments requires another appointment. Care Relay publicly describes self-assessment and handoff planning. The gallery and competitor notes do not establish market-wide uniqueness. [Care Relay](https://clearstoryhealth.com/caregiver-backup-plan) · [Devpost gallery](https://relate.devpost.com/project-gallery)

## Review traceability

| Finding in the five stage reports | Proposed resolution | Verification |
|---|---|---|
| Initial, comprehension, critic · capacity and demo count | Label both IRS scenarios and treat the SSA preference as planning evidence. | Ticket 5 specifies a ten-row expected-result matrix for each edit. Reconcile the build plan’s “two tasks” with the actual fixture. |
| All design stages · missing evidence and conflicting statuses | Use the precedence table above, with source and next step even for an empty match. | Tickets 1–4 exercise matching, ambiguous and absent evidence. |
| Initial, comprehension, critic · irrelevant near misses | Source each near-miss pair and suppress stale, unrelated or redundant messages. | Ticket 1 proves the SSA example and one negative case. |
| Critic, intermediate · changed baseline and runtime | Use local Python, one pristine fixture and a named working file. | Ticket 5 repeats the demo, rebuilds and compares UI and CLI output. |
| Comprehension, critic · source count, diagram and copy | Fix three verification placeholders, the five-versus-six relationship caption and the example missing “in your records.” | Check all ten source links and all displayed statuses before recording. |
| Critic, intermediate · public claims | Use a dated, demonstrated feature comparison and check team eligibility separately. | Review the submission against the official rules before publishing. |
| Readiness · phase ownership and release timing | Map tickets to the PRD’s existing graph, app, tests and README paths. Pick one internal Chicago-time submission target. | The official deadline remains December 11 at 8 p.m. Chicago time. |

Stage reports: [initial review](zoom_out_report.md), [comprehension](comprehension_report.md), [design critique](critic_report.md), [intermediate review](intermediate_zoom_out_report.md), [implementation readiness](implementation_readiness_report.md).
