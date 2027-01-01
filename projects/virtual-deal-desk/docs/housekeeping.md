# Keeping it clean

A messy project gives wrong answers with confidence. A short monthly pass prevents it.

## The loop

```mermaid
flowchart LR
    A[Work happens] --> B{A new<br/>ruling?}
    B -->|Yes| C[Update its home<br/>the same day]
    B -->|No| D{Finished?}
    C --> D
    D -->|Yes| E[One line in the log,<br/>delete the notes]
    D -->|No| F[Open items,<br/>with who has it]
    E --> G[Monthly<br/>housekeeping]
    F --> G
    G --> A
```

## Every day

- Put a ruling in the playbook in the chat where you made it.
- Take finished items off the open list.

## Every month, after the audit

1. Run the `housekeeping` skill.
2. Settle one or two old open questions.
3. Replace last month's change log.
4. Compare the copies you keep on purpose with their homes. The list is in `context-links.md`.
5. Delete what the skill lists, once you've agreed.

## Now and then: refresh the standards

Run `develop-standards` in refresh mode after a run of new customer paper, or when reviews keep finding no rule. It shows which rules keep getting overridden and which asks have none.

## Before you share a version

1. Raise the version in `plugin.json` and add a line to `CHANGELOG.md`. Do it for every change, even a small one, so people can tell which copy they have.
2. From the top of the toolkit, run `python3 tools/build.py`, then `python3 projects/virtual-deal-desk/tools/kit.py check --names your-list.txt`.
3. Keep that list outside this folder. It holds your customers, your people and your products.
4. Open the example and read the output. The check looks for names, customers, pay, IDs and links, but it only finds what it knows to look for.

## House rules

| Rule | Why |
|---|---|
| One doc per subject | Nobody has to guess which one is right |
| No dates in file names | Links keep working |
| No people's names | Roles outlast people |
| Never renumber | Other files cite the numbers |
| Keep a doc under about 80,000 characters | Claude reads it in one pass, so nothing at the end gets missed |
| Version and date the instructions | You can tell which one is live |

## The doc style

- Real heading styles, so the outline works.
- Three to five sentences in a section, then a break or a list.
- Bullets for things you'd scan. Sentences for things you'd explain.
- A table for lookups.
- A flowchart when there are steps, handoffs or branches.
