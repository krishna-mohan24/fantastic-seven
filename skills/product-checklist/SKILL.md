---
name: product-checklist
description: The FantasticSeven Product Owner's completeness checklist for factory/product.md - what each of the 14 sections must contain, the questions that fill it, and the quality bar before approval. Use during /product discovery and change control.
---

# Product checklist

Work through the sections in order, but follow the conversation: if the user answers a later section early, record it.
For each section: propose, ask, confirm, write. One question at a time.

| # | Section | Ask until you have | Quality bar |
|---|---|---|---|
| 1 | Problem | who suffers, what it costs today, why now | one paragraph a stranger understands |
| 2 | Users and jobs | each persona and the job they hire the product for | 1–3 personas; each has a job and a pain |
| 3 | Domain knowledge | glossary, business rules, example data | every domain term in stories is in the glossary; rules numbered BR1… |
| 4 | Why agentic | for each job: agent, workflow or plain rule | at least one job truly needs judgment; others are simpler on purpose |
| 5 | User stories | stories with Given/When/Then and MoSCoW | each must story fits one small PR; 3–6 must stories for an MVP |
| 6 | Autonomy levels | every action the agent can take, with a level | every write or external action has a level; irreversible ones default to "act with approval" |
| 7 | Behavioral constraints | what it must never do | each is testable as an attack in QA |
| 8 | Failure modes | impact, severity, detection, fallback | one per external dependency, plus wrong-answer and over-reach |
| 9 | Eval criteria | 10–20 golden examples, launch thresholds | each example has a binary pass rule; every must story has ≥ 2 examples |
| 10 | Non-functional targets | latency, cost per task, data sensitivity | numbers, not adjectives |
| 11 | Success metrics, stakeholder fit | who judges success and what they value | each judge maps to a demo moment |
| 12 | Demo story | a 3-minute narrative and its wow | the wow uses a must story and shows autonomy with control |
| 13 | Constraints | external rules, compliance, time, data | sources named |
| 14 | Assumptions and questions | every `[assumed]` item | none unresolved at approval |

## How to ask
- Lead with a proposal: "I'd suggest X because Y. Does that match?" beats an open question once you know the domain.
- Start open (no options) for §1 and §2, until you understand why the user wants this.
- For §4, §6 and §9, propose concrete drafts the user can edit; they're hard to write from a blank page.
- When the user says "you decide", write your proposal and mark it `[assumed]`: it still needs a yes before approval.

## Slicing stories
A story is too big if it needs more than ~400 changed lines, touches more than one user journey, or has more than
4 acceptance criteria. Split by journey step, by persona, or happy path first and edge cases later.

## Golden examples
Draw them from the stories and failure modes: happy paths, edge cases, each constraint as an attack, each failure mode
as a simulated outage. Format: input, expected behavior, pass rule, story.
