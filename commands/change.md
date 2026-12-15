---
description: Change the product or design mid-build - updates product.md and the decisions, then re-runs only the affected work
argument-hint: "\"<what should change>\""
---

The user wants a change during the build: `$ARGUMENTS`

1. **Product.** Run the change with the user as the Product Owner would (`/product change`): discuss it one question
   at a time, update `factory/product.md`, bump its version, add a changelog row naming the affected stories, and get
   the user's re-approval.
2. **Design.** As the Architect would (`/architect change`): find the decision records the change touches. Never edit
   an accepted record; write a new one and mark the old one `superseded by NNN`. Update `factory/architecture.md`,
   ask the user about any new decision, and flag the affected tasks in `factory/plan.md` (add new tasks if needed).
3. **Checkpoint.** In `factory/state.json`, set the affected tasks back to `todo` and their stories back to `building`
   (a story already `pr_ready` gets a follow-up branch `fix/<story>-<slug>` instead). Leave everything else alone.
4. Tell the user in a few lines: what changed, which stories and tasks will re-run, and that `/build resume` continues.
