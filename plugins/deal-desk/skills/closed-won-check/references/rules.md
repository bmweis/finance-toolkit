# How to test each rule

The rules live in `deal-desk-playbook.md` section 4. This file says how to test them, and never repeats what they say. If the two disagree, the playbook wins.

**R4 means section 4, rule 4.** The findings sheet uses the same IDs, so never renumber either one. A new rule in the playbook gets a new row here. Until it has one, test it by reading.

## Closed-won deals

| ID | Compare | With | Who fixes it | Tested by |
|---|---|---|---|---|
| R1 | Each line's period, and lines for the same product | Each other | Deal owner | Script |
| R2 | Line dates | The kind of line: subscription or one-time | Deal owner | Script |
| R3 | Year 1 and final year flags | The dates in the signed price table | Deal owner | Script |
| R4 | Billing frequency on every subscription line | Blank or filled | Deal owner | Script |
| R5 | Prices on an add-on's lines | The added amount in the amendment | Deal owner | By reading |
| R6 | List price and discount on each line | The signed price table | Deal owner | By reading |
| R7 | The last line's dates | The last committed year in the contract | Deal owner | Script |
| R8 | Changes made after a credit was issued | The contract's fees | Finance | By reading |
| R9 | Deal type | What the paper is: new, renewal or add-on | Deal owner | Script |
| R10 | A mid-term change | Whether it has its own deal | Deal owner | By reading |
| R11 | Auto-renew field | The renewal clause. Quote it | Deal owner | Script |
| R12 | Amount | The Year 1 lines added up | Finance | Script; field history by reading |
| R14 | Contract link | Opens, and is the signed copy | Deal owner | Script; signature by reading |
| R15 | Deal start, term and end | The contract, and the prior contract's end | Deal owner | Script |
| R16 | Each line's price, quantity, discount and dates | The signed price table, row by row | Deal owner | Script |
| R17 | One-time fees field | The one-time lines added up | Deal owner | Script |
| R18 | Contract link, dates and total | Every other deal for that customer | Finance | By reading |
| R19 | Contracts that have ended | A renewal or a churned deal | Deal owner | By reading |
| R20 | Product code on each line | Your current product list | Deal owner | By reading |

R13 and R21 are rules about editing, so there's nothing to test.

## Contracting-stage deals
Test R1 to R4, R12 and R20 only. There's no signed contract yet. Start each finding with "Before this deal closes:".

## The check file
`deals.json` is a list. Each item has the deal as the CRM shows it and the contract as you read it.

```json
[{
  "deal": {
    "id": "D-1001", "name": "...", "owner": "...", "stage": "closed-won",
    "type": "new", "start": "2026-07-01", "end": "2029-06-30", "term_months": 36,
    "auto_renew": false, "amount": 40000, "one_time_fees": 8000,
    "contract_link": "...",
    "lines": [{"product": "Platform", "label": "Platform Year 1", "kind": "subscription",
               "start": "2026-07-01", "end": "2027-06-30", "list_price": 40000,
               "quantity": 1, "discount": 0, "billing_frequency": "Annual",
               "year1": true, "final_year": false}]
  },
  "contract": {
    "source": "file name, date signed", "kind": "new", "start": "2026-07-01",
    "end": "2029-06-30", "term_months": 36, "auto_renew": false,
    "prior_end": null, "quotes": {"R11": "the renewal clause, word for word"},
    "lines": [{"product": "Platform", "kind": "subscription", "start": "2026-07-01",
               "end": "2027-06-30", "net": 40000}]
  }
}]
```

- `kind` on a line is `subscription` or `one_time`. On a contract, and in a deal's `type`, it's `new`, `renewal` or `add-on`.
- `discount` is money off each unit. Turn a percentage into money first.
- **Blank and not looked at are different.** Use `null` when the CRM field is blank. Leave the key out when you didn't pull it, and the script lists it as not checked.
- Couldn't read the contract? Leave `contract` out. The script opens R14 and skips the rules that need it.
- Put only committed years in the contract's `lines`.

## What the script can't tell you
It compares what you typed. If you misread the contract, every rule can pass and the deal is still wrong. Check the total you typed against the total printed in the contract.
