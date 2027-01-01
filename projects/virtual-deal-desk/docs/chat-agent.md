# Run it as a chat agent

The goal: a rep asks in the channel, and the answer is in the thread before they've switched tabs.

## How it flows

```mermaid
sequenceDiagram
    participant CRM
    participant Channel
    participant Agent
    participant Approver
    CRM->>Channel: Review requested (deal, owner, links)
    Channel->>Agent: Mention starts the review
    Agent->>Agent: Read the contract, draft and rules
    Agent->>Channel: Short reply to the rep
    Agent->>Approver: Decisions only, recommendation first
    Approver->>Channel: Approve or change
    Agent->>Channel: What's fixed, what's still open
```

## Set it up

1. **One channel, one thread per deal.** Have the CRM post when a deal enters contracting. Include the deal ID, so the agent always finds the right thread.
2. **Give the agent the same plugin and project the team uses.** A second copy will drift.
3. **Keep the channel instructions short.** Say when to act, who to tag and what never to post. Leave the rules in the playbooks.
4. **Check its access.** It needs to read the CRM, the contract library and the project docs. Test it as the agent, not as you.

## Channel instructions to paste

```
When a "Contract review requested" post mentions you, run the contract-review
skill on that deal in its thread. Don't wait for a person.

- Look up what you can. If something is missing, ask for all of it in one reply.
- Reply to the rep in 10 lines or fewer: status, then what to fix.
- Tag the approver only when there's a decision. Lead with a recommendation.
- Say "approved" only when the deal meets every auto-approve condition.
- Never edit the CRM. Never post fallback positions or another customer's terms.
- Give more detail only when someone asks.
- When a new version is posted, say only what's fixed, still open or new.
```

## What it may do alone

| Alone | Only after a yes |
|---|---|
| Read deals, contracts and drafts | Change a deal |
| Price options | Send anything to a customer |
| Post in the deal's thread | Record an approval |
| Auto-approve a fully standard deal | Agree to a non-standard term |
| Add suggestions to a draft | Edit a signed document |

## Roll it out in stages

1. **Shadow.** It drafts, and you post. Compare its calls with yours.
2. **Supervised.** It posts, and you read every thread.
3. **Standard deals.** It auto-approves the simple ones.

Move up a stage when you've gone two weeks without correcting it on something that mattered.

## Keep the post short

The first version of any agent writes too much. Give it a fixed format and a line limit. If someone wants the full review, link to it.
