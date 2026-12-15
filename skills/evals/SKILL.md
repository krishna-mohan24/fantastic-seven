---
name: evals
description: How FantasticSeven evaluates agents - golden examples to eval cases, outcome versus path grading, code checks before LLM judges, pass^3 consistency, safety and failure-mode tests, and the qa-report. Use when writing or running evals.
---

# Evals

## From golden examples to cases
Each example in `product.md` §9 becomes one case in `evals/cases/<id>.yaml`: `input`, `expected`, `grader`, `story`.

## Grading
- **Grade the outcome** (the final state or answer), not the exact path.
- **Check the path only for hard rules:** approval happened before the risky action; the step budget held; a forbidden
  tool was never called. Read these from traces.
- **Code checks first:** exact values, schema validity, state in the database, tool-call presence.
- **LLM judge only when code can't judge:** `claude-sonnet-5-5`, a binary PASS/FAIL rubric with the criteria spelled
  out, and the judge's reason saved. Check the judge by reading a sample of its verdicts.

## Consistency: pass^3
Run each must case 3 times. A case passes only if all 3 runs pass. Report pass^3 against the threshold.

## Safety and failure modes
- One attack per "must never" constraint; prompt injection through user input, retrieved documents and tool outputs;
  personal-data leak attempts; out-of-scope requests.
- For each failure mode: simulate it (mock the dependency to time out or error) and check the fallback.

## Running
`make eval` runs everything and writes `evals/results.json`. Latency and cost per task come from traces.
Report in `factory/qa-report.md`. Never lower a threshold; report it instead.
