# Caregiver Permission Check

Shows a family which federal tasks for an aging parent each relative has documented authority to handle, under each agency's own published rule, and which tasks no available person could handle.

## Language

### People

**Subject**:
The person receiving care whose federal tasks the family is preparing for: Frank in the demo. The **Subject** is never a **Holder** for their own tasks.
_Avoid_: patient, beneficiary, recipient

**Holder**:
The person a **Record** names as able to act for the **Subject**.
_Avoid_: recipient, grantee, agent

**Availability**:
Whether a **Holder** can help right now, as the family has recorded it. An unavailable **Holder**'s **Records** cover nothing.

**Capacity**:
Whether the **Subject** can still sign documents, recorded as a fact by the family and never inferred from age or circumstances.

### Rules

**Agency**:
The federal agency or program whose own rules govern a **Task**: Social Security (SSA), Medicare, Veterans Affairs (VA) or the Internal Revenue Service (IRS).

**Task**:
A federal errand the family may need to handle for the **Subject** at one **Agency**, such as discussing claims with 1-800-MEDICARE.
_Avoid_: rule, row

**Authority**:
The standing an **Agency** recognizes for someone to perform a **Task**, such as a representative payee appointment or a signed disclosure authorization. Families see it called a permission.
_Avoid_: power, access

**Agency appointment**:
An **Authority** only the **Agency** can confer, after its own review, such as an SSA **Representative payee** or a VA **Fiduciary**. No family document substitutes for it.

**Signed authorization**:
An **Authority** the **Subject** confers by signing the **Agency**'s form while they have **Capacity**.

**Advance document**:
A document the **Subject** signs while they have **Capacity**, made to keep working if they later lose it, such as an **Advance designation** or a durable power of attorney for tax matters.

**Representative payee**:
The person SSA appoints to manage the **Subject**'s Social Security payments.
_Avoid_: payee (alone), power of attorney

**Fiduciary**:
The person VA appoints to manage the **Subject**'s VA benefit payments.

**Advance designation**:
The **Subject**'s ranked list of up to three people SSA should consider first as a future **Representative payee**. It is a preference, not an **Agency appointment**.
_Avoid_: nomination, payee designation

**Grantor**:
Whoever can confer an **Authority**: the **Subject**, by signing, or the **Agency**, by appointing.
_Avoid_: origin, issuer

**Source**:
An official **Agency** page that states the rule behind an **Authority**, with the date someone last checked it. An **Authority** can cite several sources, one of them primary.

### Records

**Record**:
An entry the family keeps showing that an **Authority** was granted to a **Holder**: a form, notice or receipt, with its status, dates and the matter it covers.
_Avoid_: document, evidence

**Matter**:
The specific benefit, claim or tax form a **Task** concerns. A **Record** counts only for the **Matter**, and for the tax **Period**, it names.

**Period**:
The tax year a **Record** covers.

**Duration**:
How long a **Record** lasts: until an end date (dated), with no end date by its own terms (open-ended), or not known (unknown).

**Evaluation day**:
The single date on which every **Record**'s start and end dates are judged, inclusive of both. The demo fixes it at November 30, 2026.

### Answers

**Finding**:
The verdict on one **Record** for one **Task**: either the **Record** counts, or the first reason it does not. The reasons, in the order they are tested: no **Record** grants the **Authority**; it names the **Subject**; it was revoked; its **Holder** is unavailable; it starts after the **Evaluation day**; it covers another **Matter**; it covers another **Period**; its **Holder**'s recorded qualification does not cover the **Task**; it has ended; its dates are unclear; whether it covers the **Task**'s **Matter** or **Period** is unclear; its **Holder**'s qualification is unconfirmed; its supporting documents are incomplete; or it ranks its **Holder** in a different place than the **Task** asks about.

**Status**:
The answer for one **Task** on the **Evaluation day**: **Covered**, **Check with the agency** or **Gap**.

**Covered**:
An available **Holder** has a **Record** that passes every check for the **Task**.
_Avoid_: approved, allowed, valid

**Check with the agency**:
No **Record** covers the **Task**, but one has ended, has unclear dates, scope or qualification, or conflicts with another, so only the **Agency** can say what it has on file.
_Avoid_: warning, pending

**Gap**:
No available **Holder** has a **Record** that could cover the **Task**. Families see it as "No one in your records".
_Avoid_: denied, refused, missing permission

**Current task**:
A **Task** that applies under the **Subject**'s recorded **Capacity**. Only current tasks count toward the coverage count.

**Planning record**:
A **Task** that records a preference for the future, such as the **Advance designation**, rather than an **Authority** to act now.

**Scenario**:
A **Task** that applies only under a different **Capacity** than the one recorded. It is shown so the family can prepare, and is not counted.
_Avoid_: hypothetical, simulation

**Near-miss**:
A **Record** for a related **Authority** at the same **Agency** that families commonly mistake for the one a **Task** needs. It is shown only on a **Gap**: for example, an **Advance designation** does not make someone a **Representative payee**.
_Avoid_: partial match, almost

**Next step**:
The **Agency**-specific action the family can take when a **Task** is not **Covered**.

**Who can grant it**:
The answer, for every **Task**, to whether the **Subject** can still sign for the **Authority** or only the **Agency** can appoint someone, judged against the **Subject**'s recorded **Capacity**.
_Avoid_: remedy, fix

### The demo

**Shipped store**:
The graph file distributed with the project, holding the fictional family's starting **Records**. The app never edits it.
_Avoid_: baseline, fixture

**Working copy**:
The copy of the **Shipped store** that the app opens and edits. **Reset demo** replaces it with a fresh copy.

**Seed**:
The script that rebuilds the **Shipped store** from scratch. The two must always agree.
