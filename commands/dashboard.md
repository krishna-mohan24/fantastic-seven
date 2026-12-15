---
description: Open the factory dashboard - cost, agents, the live build graph, questions and gates
allowed-tools: Bash(python3:*)
---

Generate and open the FantasticSeven dashboard for this project.

1. Run:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/dashboard.py" "$PWD"
   ```

   If `CLAUDE_PLUGIN_ROOT` is empty, find the script with
   `find ~/.claude/plugins -path '*fantastic-seven*/scripts/dashboard.py' | head -1` and run that path instead.

2. If it reports that there is no `factory/` folder, tell the user to run `/product` first and stop.

3. Otherwise, tell the user in two or three lines:
   - the path of `factory/dashboard.html` (it opens in the browser)
   - that while `/build` runs, the page regenerates on every agent event and reloads itself
   - that costs are estimates from the agents' transcripts and can differ from the bill

Don't summarize the dashboard's numbers unless the user asks.
