// Fictional family. Run against a new store. ISO dates are inclusive.
CREATE (:Person {id: 'frank', name: 'Frank', role: 'Father and veteran', subject: true, available: true, capacity: 'capable'}),
       (:Person {id: 'maya', name: 'Maya', role: 'Daughter and usual caregiver', subject: false, available: true}),
       (:Person {id: 'elena', name: 'Elena', role: 'Daughter and backup caregiver', subject: false, available: true});

CREATE (:Agency {id: 'ssa', name: 'Social Security'}),
       (:Agency {id: 'medicare', name: 'Medicare'}),
       (:Agency {id: 'va', name: 'VA'}),
       (:Agency {id: 'irs', name: 'IRS'});

MATCH (agency:Agency {id: 'ssa'}), (holder:Person {id: 'maya'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'ssa-payments', position: 1,
                   name: 'Manage monthly Social Security payments', matter: 'Monthly retirement benefits'}),
       (auth:Authority {id: 'ssa-payments', name: 'SSA-appointed representative payee',
                        next_step: 'Contact SSA about a change of payee. SSA reviews the candidate and makes the appointment.'}),
       (src:Source {id: 'ssa-payments', title: 'Representative payee FAQ',
                    url: 'https://www.ssa.gov/payee/faqrep.htm', checked: '2026-11-30'}),
       (rec:Record {id: 'ssa-payments', name: 'SSA payee appointment notice', status: 'active',
                    valid_from: '2026-07-01', duration: 'open',
                    matter: 'Monthly retirement benefits', scope: 'matching',
                    qualification: 'confirmed',
                    details: 'The appointment notice covers management of monthly retirement benefits.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: false}]->(agency),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'ssa'}), (holder:Person {id: 'elena'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'ssa-planning', position: 2, planning: true,
                   name: 'Identify the first preferred future payee', matter: 'Future payee selection'}),
       (auth:Authority {id: 'ssa-planning', name: 'Prior advance designation',
                        next_step: 'Ask SSA which preferences it has retained for a future payee change.'}),
       (src:Source {id: 'ssa-planning', title: 'SSA operating instructions on advance designation',
                    url: 'https://secure.ssa.gov/apps10/poms.nsf/lnx/0200502085', checked: '2026-11-30'}),
       (rec:Record {id: 'ssa-planning', name: 'Advance designation receipt', status: 'active',
                    valid_from: '2024-03-01', duration: 'open',
                    matter: 'Future payee selection', scope: 'matching',
                    qualification: 'confirmed', designation_order: 1,
                    details: 'Frank listed one preferred person before SSA appointed his current payee. This is the first remaining preference.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: true}]->(subject),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'ssa'}), (holder:Person {id: 'elena'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'ssa-claim', position: 3,
                   name: 'Represent Frank in his SSA appeal', matter: 'Retirement benefit calculation appeal'}),
       (auth:Authority {id: 'ssa-claim', name: 'Written appointment for the SSA appeal',
                        next_step: 'Ask SSA how to file a written appointment for this appeal, including Form SSA-1696.'}),
       (src:Source {id: 'ssa-claim', title: 'SSA appointment of a representative',
                    url: 'https://www.ssa.gov/forms/ssa-1696.html', checked: '2026-11-30'}),
       (rec:Record {id: 'ssa-claim', name: 'SSA-1696 for retirement appeal', status: 'active',
                    valid_from: '2026-06-01', duration: 'open',
                    matter: 'Retirement benefit calculation appeal', scope: 'matching',
                    qualification: 'confirmed', qualified_person: 'elena',
                    details: 'The family recorded an eligible non-attorney representative and a signed appointment filed for this specific appeal.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: false}]->(subject),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'medicare'}), (holder:Person {id: 'elena'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'medicare-claims', position: 4,
                   name: 'Discuss claims with 1-800-MEDICARE', matter: 'Medicare claims information'}),
       (auth:Authority {id: 'medicare-claims', name: 'CMS-10106 claims disclosure authorization',
                        next_step: 'Ask 1-800-MEDICARE to confirm the recipient, claims scope and end date on the authorization.'}),
       (src:Source {id: 'medicare-claims', title: 'CMS-10106 disclosure form and instructions',
                    url: 'https://www.cms.gov/cms10106-authorization-disclose-personal-health-information', checked: '2026-11-30'}),
       (rec:Record {id: 'medicare-claims', name: 'CMS-10106 claims release', status: 'active',
                    valid_from: '2026-01-01', duration: 'dated', valid_to: '2027-12-31',
                    matter: 'Medicare claims information', scope: 'matching',
                    qualification: 'confirmed',
                    details: 'Frank signed a release naming one recipient for Medicare claims information through the recorded end date.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: false}]->(subject),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'va'}), (holder:Person {id: 'elena'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'va-information', position: 5,
                   name: 'Ask VA about a pending claim', matter: 'Status of pending hearing-loss claim'}),
       (auth:Authority {id: 'va-information', name: 'VA Form 21-0845 disclosure authorization',
                        next_step: 'Ask VA which 21-0845 it has on file and whether it covers the pending claim status.'}),
       (src:Source {id: 'va-information', title: 'VA 21-0845 form and instructions',
                    url: 'https://www.vba.va.gov/pubs/forms/VBA-21-0845-ARE.pdf', checked: '2026-11-30',
                    extra_url: 'https://www.va.gov/forms/21-0845/'}),
       (rec:Record {id: 'va-information', name: 'VA 21-0845 claim status release', status: 'active',
                    valid_from: '2026-06-01', duration: 'open',
                    matter: 'Status of pending hearing-loss claim', scope: 'matching',
                    qualification: 'confirmed',
                    details: 'Frank signed this release before the fiduciary appointment. The copy identifies one recipient and includes the status of his pending claim.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: false}]->(subject),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'va'}), (holder:Person {id: 'elena'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'va-claim', position: 6,
                   name: 'Prepare and present the VA claim', matter: 'Hearing-loss compensation claim'}),
       (auth:Authority {id: 'va-claim', name: 'One-time VA representative for a particular claim',
                        next_step: 'Ask VA about the one-time appointment on 21-22a and the joint no-fee statement for this claim.'}),
       (src:Source {id: 'va-claim', title: '38 CFR 14.630, authorization for a particular claim',
                    url: 'https://www.govinfo.gov/content/pkg/CFR-2025-title38-vol1/pdf/CFR-2025-title38-vol1-sec14-630.pdf', checked: '2026-11-30',
                    extra_url: 'https://www.vba.va.gov/pubs/forms/VBA-21-22A-ARE.pdf'}),
       (rec:Record {id: 'va-claim', name: 'VA 21-22a and joint no-fee statement', status: 'active',
                    valid_from: '2026-06-01', duration: 'open',
                    matter: 'Hearing-loss compensation claim', scope: 'matching',
                    qualification: 'confirmed', qualified_person: 'elena',
                    details: 'The family recorded a first-time appointment for this particular claim and a no-fee statement signed by both parties and filed with the VA office handling it.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: false}]->(subject),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'va'}), (holder:Person {id: 'maya'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'va-payments', position: 7,
                   name: 'Manage VA benefit payments', matter: 'Monthly VA benefit payments'}),
       (auth:Authority {id: 'va-payments', name: 'VA-appointed fiduciary',
                        next_step: 'Contact the VA Fiduciary Program about a replacement. VA selects and appoints the fiduciary.'}),
       (src:Source {id: 'va-payments', title: 'VA fiduciary selection for beneficiaries',
                    url: 'https://www.benefits.va.gov/fiduciary/beneficiary.asp', checked: '2026-11-30'}),
       (rec:Record {id: 'va-payments', name: 'VA fiduciary appointment notice', status: 'active',
                    valid_from: '2026-08-01', duration: 'open',
                    matter: 'Monthly VA benefit payments', scope: 'matching',
                    qualification: 'confirmed',
                    details: 'The notice identifies the fiduciary appointed to manage Frank’s VA payments.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: false}]->(agency),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'irs'}), (holder:Person {id: 'elena'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'irs-information', position: 8,
                   name: 'Receive tax information', matter: 'Form 1040 individual income tax', period: '2025'}),
       (auth:Authority {id: 'irs-information', name: 'Form 8821 tax information authorization',
                        next_step: 'Ask the IRS about Form 8821 for the named designee, Form 1040 and tax year 2025.'}),
       (src:Source {id: 'irs-information', title: 'IRS Form 8821 tax information authorization',
                    url: 'https://www.irs.gov/forms-pubs/about-form-8821', checked: '2026-11-30'}),
       (rec:Record {id: 'irs-information', name: 'IRS 8821 disclosure authorization', status: 'active',
                    valid_from: '2026-01-15', duration: 'open',
                    matter: 'Form 1040 individual income tax', period: '2025', scope: 'matching',
                    qualification: 'confirmed',
                    details: 'Frank signed Form 8821 for disclosure of individual income tax information for the recorded year.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: false}]->(subject),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'irs'}), (holder:Person {id: 'elena'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'irs-capable', position: 9, applies_when: 'capable',
                   name: 'Represent Frank while he can sign', matter: 'Form 1040 individual income tax', period: '2025'}),
       (auth:Authority {id: 'irs-capable', name: 'Form 2848 for an eligible representative',
                        next_step: 'Ask the IRS about a signed Form 2848 covering this tax matter and year and an eligible representative.'}),
       (src:Source {id: 'irs-capable', title: 'IRS instructions for Form 2848',
                    url: 'https://www.irs.gov/instructions/i2848', checked: '2026-11-30'}),
       (rec:Record {id: 'irs-capable', name: 'IRS 2848 for the 2025 tax matter', status: 'active',
                    valid_from: '2026-01-15', duration: 'open',
                    matter: 'Form 1040 individual income tax', period: '2025', scope: 'matching',
                    qualification: 'confirmed', qualified_person: 'elena',
                    details: 'Frank signed the appointment. His adult daughter signed the representative declaration as an immediate family member for this matter and year.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: false}]->(subject),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (agency:Agency {id: 'irs'}), (holder:Person {id: 'elena'}), (subject:Person {subject: true})
CREATE (task:Task {id: 'irs-incapacity', position: 10, applies_when: 'incapacity',
                   name: 'Represent Frank if he loses capacity', matter: 'Form 1040 individual income tax', period: '2025'}),
       (auth:Authority {id: 'irs-incapacity', name: 'Broad durable tax power plus agent-completed Form 2848',
                        next_step: 'Ask the IRS to review the durable tax power, the agent-completed 2848 and the representative’s eligibility for this matter.'}),
       (src:Source {id: 'irs-incapacity', title: 'Taxpayer Advocate guidance on durable powers for IRS representation',
                    url: 'https://www.taxpayeradvocate.irs.gov/news/nta-blog/nta-blog-when-to-use-a-durable-power-of-attorney-to-authorize-representation-before-the-irs/2022/10/', checked: '2026-11-30',
                    extra_url: 'https://www.irs.gov/pub/opr-taxpros/durable-poa-in-lieu-of-2848.pdf'}),
       (rec:Record {id: 'irs-incapacity', name: 'Alternative scenario tax representation packet', status: 'active',
                    valid_from: '2026-01-15', duration: 'open',
                    matter: 'Form 1040 individual income tax', period: '2025', scope: 'matching',
                    qualification: 'confirmed', qualified_person: 'elena', bundle: 'complete',
                    details: 'In this alternative scenario, Frank previously signed a durable power authorizing federal tax representation. His adult daughter submits it with the 2848 she completed as agent, including the immediate-family declaration, Form 1040 and tax year 2025.'}),
       (task)-[:AT]->(agency), (task)-[:REQUIRES]->(auth),
       (auth)-[:ISSUED_BY]->(agency), (auth)-[:CITES]->(src),
       (auth)-[:GRANTED_BY {in_advance: true}]->(subject),
       (rec)-[:GRANTS]->(auth), (rec)-[:NAMES]->(holder);

MATCH (preference:Authority {id: 'ssa-planning'}), (appointment:Authority {id: 'ssa-payments'})
CREATE (preference)-[:CONFUSED_WITH {source_id: 'ssa-planning',
    explanation: 'A prior designation identifies whom SSA should consider. Managing payments requires a separate SSA appointment.'}]->(appointment);
