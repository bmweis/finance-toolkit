# Build your own

Build it in this order. Each step is useful on its own, so you can stop at any point.

```mermaid
flowchart TD
    A[Write down<br/>your rules] --> B[Set up<br/>the project]
    B --> C[Review contracts<br/>by hand with Claude]
    C --> D[Turn what repeats<br/>into skills]
    D --> E[Check closed deals]
    E --> F[Let the team in]
    F --> G[Put it in chat]
    C -.->|New ruling| A
    E -.->|New ruling| A
```

## 1. Write down your rules

Your rules go in `project/docs/contract-positions-playbook.md`. Tag each one RULED or PROPOSED, so Claude never enforces a guess. There are two ways to start.

### From your own contracts

Best if you've negotiated a lot but never wrote it down. Run the `develop-standards` skill on 15 to 20 contracts and a template or two.

```mermaid
flowchart LR
    A[Pick a fair<br/>sample] --> B[List every ask<br/>and its outcome]
    B --> C[Count<br/>the patterns]
    C --> D[Owner rules,<br/>one at a time]
    D --> E[Write the<br/>playbook]
    E --> F{Matches three<br/>held-back deals?}
    F -->|Yes| G[Use it]
    F -->|No| D
```

- Keep the redlines. A signed copy shows where you landed, not what they asked for.
- Include easy deals too. A pile of hard ones makes every ask look normal.
- Counts aren't rules. Something you agreed to five times may be fine, or a mistake made five times.

### From your head

Best if you have few contracts. Answer the ten questions you get asked most, then add rules as reviews bring them up.

You don't need to finish it. Every review will teach you a rule you didn't know you had.

## 2. Set up the project

1. Create a Claude project.
2. Paste `project/instructions.md` into its instructions.
3. Add the seven files in `project/docs/`.
4. Fill in `context-links.md`. It's the file every skill reads first, and it tells them which tools you use.
5. Connect your CRM, document drive and chat.
6. Run the [example](../example/README.md), so you know what right looks like.

## 3. Review contracts by hand

Run real reviews in the project for two or three weeks. When you correct Claude, ask it to update the playbook in the same chat. This is where the system gets good.

## 4. Turn what repeats into skills

By now you'll know which steps repeat. Install the plugin if you haven't yet, and turn off older copies of the same skills.

**The test for a good skill:** you can change a price rule without touching the skill.

## 5. Check closed deals

- Run the weekly check on last month's deals. Expect it to find a lot the first time.
- Fix those with the monthly audit, one approved row at a time.
- Then stop the errors at the source: a CRM workflow, a required field, a retired product code.

Schedule the check once two runs in a row have been right.

## 6. Let the team in

- Write the people-facing guide from `how-it-works.md`. Add screenshots of a real deal.
- Give people view access to the project. Their own CRM and drive permissions decide what they can change.
- Pick two friendly reps to go first.

## 7. Put it in chat

See [Run it as a chat agent](chat-agent.md). Do this last. A chat agent makes good rules faster and bad rules louder.

## Before you go live

- [ ] Every example number is replaced
- [ ] The never-agree list is confirmed by whoever owns legal risk
- [ ] Every rule names an approver by role
- [ ] The template IDs open the current templates
- [ ] A test deal went from request to release
- [ ] Someone other than you ran it without help
- [ ] A second person can open everything, and knows how to fix it
