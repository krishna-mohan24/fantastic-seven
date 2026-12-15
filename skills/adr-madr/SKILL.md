---
name: adr-madr
description: How FantasticSeven writes architecture decision records in the MADR format - numbering, status, supersession and traceability to product.md. Use whenever writing or changing a file in factory/adr/.
---

# Decision records (MADR)

- **One decision per file:** `factory/adr/NNN-<kebab-title>.md`, numbered from 001 without gaps, from
  `templates/adr.md`.
- **Title:** a short noun phrase for the decision, e.g. `003-supervisor-topology`, not a question.
- **Status:** `proposed` while discussing, `accepted` once the user decides, `superseded by NNN` when replaced.
- **Never edit an accepted decision.** Replace it: new record, old one marked superseded. Fixing typos is fine.
- **Context** cites `product.md` sections (`§6 autonomy`, `s03`, `C2`), so the traceability check can follow it.
- **Options:** 2–3 real ones, each with honest pros and cons. Include the default stack's choice when relevant.
- **Decision** names who decided (the user) and the date, and notes the Architect's recommendation if it differed.
- **Consequences** list what becomes easier, what becomes harder, and the plan tasks it creates.
- **serves:** in the front matter lists the product items it covers. The traceability table in `architecture.md` is
  built from these.

Keep records short: a reader should get the decision and its reason in under a minute.
