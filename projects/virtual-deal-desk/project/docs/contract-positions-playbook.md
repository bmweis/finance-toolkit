# Contract positions playbook (updated [DATE])

What our paper says, what we accept, and what we won't. A rule about the contract lives here and only here.

> **Every number below is a made-up example.** Replace them all before anyone uses this.

**Tags:** RULED = the owner decided it. TEMPLATE = it's in our current paper. PROPOSED = Claude's suggestion, not enforced yet. PRECEDENT = given once, fine to consider again. ONE-OFF = given once, never again. MISS = shouldn't have happened.

## 1. Pricing
- RULED: Prices go up every year. The default step is [6%]. Each year is the prior year's rounded price plus the step, rounded to the cent.
- RULED: Prorate on exact days, counting both the first and the last. Never assume 365.
- RULED: A waived fee is a 100% discount. It stays on the paper and on the deal, so the value stays visible.
- RULED: Standard multi-year discount: [2%] for each committed year beyond [2].
- RULED: A product folded into a bundled price is named in the notes as included. The CRM still lists it on its own line.

## 1a. Approval rules for priced options
The paperwork builder reads this table on every run. To change a rule, edit a row. Rows with "—" are notes, not approvals.

| ID | Rule | When | Approver | Status | Says |
|---|---|---|---|---|---|
| A1 | 1-year renewal under the aim | deal_type == 'renewal' and years == 1 and uplift_pct < 8 | CFO | EXAMPLE | 1-year renewal at +{uplift_pct:.2f}% is under the aim. Gap: {gap_aim}. |
| A2 | Yearly step under the floor | years > 1 and not all_flat and min_step_pct < 4 | CFO | EXAMPLE | Yearly step under 4%. Gap vs 6%: {gap_6}. |
| A3 | Flat multi-year price, no added scope | years > 1 and all_flat and not adds_scope | CFO or CRO | EXAMPLE | Flat {years}-year price. Gap vs 6%: {gap_6}; vs 4%: {gap_4}. |
| A4 | Priced period over 12 months | over_12_months | CFO | EXAMPLE | A priced period runs over 12 months. |
| A5 | Longer payment terms | payment_net_days > max(30, original_net_days) | CFO | EXAMPLE | Net {payment_net_days} asked. |
| A6 | Customer exit right | has_exit | CFO | EXAMPLE | Any exit or termination right is the CFO's call. |
| A7 | Mid-term price decrease | has_decrease | CFO | EXAMPLE | Needs approval before anything is booked. |
| N1 | Module dropped at renewal | has_drop | — | EXAMPLE | The renewal books lower. Say the ARR change in the post. |

Gap rates: 6%, 4%. One-year renewal aim: 8%.

**Choices the requester makes.** The builder asks; it never picks.

| ID | Choice | Ask when | Options | Standard |
|---|---|---|---|---|
| Q1 | Escalate the add-on in its first full year? | The deal adds a product | Escalate / Hold flat | Section 1 |
| Q2 | Show the discount on the paper? | A price is below list | Show list, discount and net / Show net only | Section 1 |

## 2. Term and exits
- RULED: No priced period runs longer than 12 months. Extra months are their own prorated row.
- RULED: Add-ons end the same day as the main contract.
- RULED: Optional years start only when the customer asks in writing.
- RULED: No open-ended termination for convenience on a multi-year deal. Offer public-sector customers [one exit at the end of Year 1, on 90 days' notice] instead.

## 3. Payment
- TEMPLATE: Net [30]. First period invoiced at signature, later years in advance.
- RULED: The billing contact is filled in before the customer signs.

## 4. Service levels
- TEMPLATE: Service credits are the only money remedy.
- RULED: The SLA exhibit goes in every amendment.

## 5. Paper and wording
- RULED: The original agreement decides which entity and template to use, not the latest amendment.
- RULED: Number amendments in order and count every signed one.
- RULED: An error in the signed paper gets fixed in one sentence both sides sign. Never fix it quietly.
- RULED: A handwritten change needs both sides' initials.

**Standard sentences** (made-up examples; paste yours, because the checker compares word for word):
- Entire agreement: "This Agreement is the parties' whole agreement on its subject and replaces earlier discussions about it."
- Add-on closing sentence: "The added Services end on the same day as the Original Agreement."
- Renewal closing sentence: "The Original Agreement continues through [DATE] and then ends unless both parties sign another renewal."

**Entities:** [Example Software, Inc.] signs everything. Old names that are no longer right: [Example Software LLC].

## 6. Clause by clause
| Clause | Our standard | If the customer asks |
|---|---|---|
| Liability cap | [Fees paid in the prior 12 months. Only fraud and willful misconduct sit outside it] | [CFO decides. Never add an exception without its own cap] |
| Data breach cap | [$500,000] | [CFO decides, up to the cyber insurance limit] |
| Indemnity | [Third-party IP claims only] | [CFO decides] |
| Breach notice | [72 hours after we confirm it] | [The rep may agree to 48. Shorter goes to Security] |
| Cure period | [30 days, both sides] | [CFO decides] |
| Insurance | [$1M general liability, $2M cyber] | Agree at or below what you carry |
| Governing law | [The customer's state] | [CFO decides on anything else] |
| Auto-renewal | [None. Renewals are signed] | [CFO decides] |
| Logo use | [We may list the customer by name and logo] | [The rep may agree to ask first, or drop it] |

## 7. Never agree
Always goes to the [OWNER ROLE]. Nobody else concedes these.
1. [Uncapped liability, including an uncapped path created by narrowing an exclusion]
2. [Open-ended termination for convenience on a multi-year deal]
3. [Most-favored pricing]
4. [Money remedies beyond service credits]

## 8. Precedents
One short entry per deal: what was given, why, and the tag. A precedent supports a yes. It never replaces the approval. When this section gets long, move it to its own doc and leave a pointer here.

## 9. Standing checks
- Diff every new version against the last one, and against the current template.
- Read the list of exceptions to the liability cap word by word.
- When customer terms govern, make sure each protection you need survives them.
- Every right you offer says what happens when it's used.
