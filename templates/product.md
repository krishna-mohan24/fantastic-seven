---
status: draft            # draft | approved. Only the user approves, and only when every checklist row is confirmed or n/a.
version: 0.1
approved_by:
approved_on:
---

# Product: <name>

> The single source of truth for *what* we build and *why*. Never *how*: technology belongs to the Architect.
> Every statement is **confirmed** (the user said so) or **assumed** (marked `[assumed]` and listed in §14).

## Completeness checklist

| # | Section | State |
|---|---|---|
| 1 | Problem | open |
| 2 | Users and jobs | open |
| 3 | Domain knowledge | open |
| 4 | Why agentic | open |
| 5 | User stories | open |
| 6 | Autonomy levels | open |
| 7 | Behavioral constraints | open |
| 8 | Failure modes | open |
| 9 | Eval criteria | open |
| 10 | Non-functional targets | open |
| 11 | Success metrics and stakeholder fit | open |
| 12 | Demo story | open |
| 13 | Constraints | open |
| 14 | Assumptions and open questions | open |

States: `open` · `confirmed` · `n/a` (only when the user says so).

## 1. Problem
<Who has the problem, what it costs them today, and why it matters now.>

## 2. Users and jobs
| Persona | Job to be done | Today's pain |
|---|---|---|

## 3. Domain knowledge
**Glossary**
| Term | Meaning |
|---|---|

**Business rules**
- BR1: <rule>

**Example data:** <where it comes from, or a small sample>

## 4. Why agentic
| Job | Agent, workflow or rule? | Why |
|---|---|---|

## 5. User stories
| ID | Story | Priority | Scope |
|---|---|---|---|
| s01 | As a <persona>, I want <goal> so that <value> | must | MVP |

Priority: must · should · could · won't. Scope: MVP · stretch · out of scope.

### s01 acceptance criteria
- **Given** <context> **when** <action> **then** <outcome>

## 6. Autonomy levels
| Agent action | Level | Why |
|---|---|---|
| <action> | suggest only / act with approval / act on its own | |

## 7. Behavioral constraints
The solution must never:
- C1: <never do X, whatever the user asks>

## 8. Failure modes
| ID | Failure | User impact | Severity | Detected by | Fallback or escalation |
|---|---|---|---|---|---|

## 9. Eval criteria
**Golden examples** (10–20, binary pass/fail)
| ID | Input | Expected behavior | Story |
|---|---|---|---|
| g01 | | | s01 |

**Launch thresholds:** <e.g. 90% of golden examples pass all 3 runs (pass^3); 0 constraint violations>

## 10. Non-functional targets
| Target | Value |
|---|---|
| Latency (p95, per task) | |
| Cost per task | |
| Data sensitivity and privacy | |

## 11. Success metrics and stakeholder fit
| Who judges success | What they care about most | How the demo shows it |
|---|---|---|

**Metrics:** <measurable outcomes>

## 12. Demo story
<A 3-minute narrative. Mark the "wow" moment.>

## 13. Constraints
<External rules, compliance, client requirements, time, data limits.>

## 14. Assumptions and open questions
| ID | Item | Confirmed or assumed | Resolution |
|---|---|---|---|

## Changelog
| Date | Change | Stories affected |
|---|---|---|
