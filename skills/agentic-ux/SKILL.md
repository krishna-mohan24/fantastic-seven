---
name: agentic-ux
description: UX patterns for agentic apps - transparency, control, approvals, streaming, generated UI, states and accessibility - plus the self-review checklist for each screen. Use when designing or building UI for agents.
---

# Agentic UX

## Transparency
- A live activity timeline in plain language ("Checking 3 invoices against the contract…"), not spinners.
- Stream text and steps as they happen; show which tool or agent is working.
- RAG answers show their sources, linked to the passage.
- Before an action, preview what will happen.

## Control
- **Approval card** for each "act with approval" action: what will happen, why, the impact, and approve / edit /
  reject. Editing changes the action's parameters before resuming.
- A **stop** button always visible while a run is active; stopping is immediate and says what was left undone.
- Undo where the backend supports it; otherwise say clearly that an action is final.

## Generated UI
Map stream events to components (cards, tables, charts, forms). Unknown events fall back to readable text.

## States
Loading (skeletons), empty (with a next step), error (what happened and what to do), reconnecting (keeps the stream).

## Accessibility
Keyboard for everything, visible focus, contrast AA, ARIA live regions for streamed text, reduced-motion support.

## Self-review checklist (screenshot each screen)
- [ ] One clear goal; visual hierarchy leads to it
- [ ] Spacing and alignment on the grid; consistent components and tokens
- [ ] Contrast passes; works in the demo's display (projector, laptop)
- [ ] Empty, loading, error and reconnecting states exist
- [ ] Approval and stop are obvious
- [ ] The demo's wow moment looks as good as it is
