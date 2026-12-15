---
description: Send Claude Code telemetry (metrics, logs, traces) to a local Grafana stack - asks before changing your settings
argument-hint: "[up | down | on | off | status]"
allowed-tools: Bash(python3:*), Bash(docker:*)
---

Set up observability for Claude Code with a local Grafana stack (OTel collector, Prometheus, Loki, Tempo, Grafana in one
container). The script is `${CLAUDE_PLUGIN_ROOT}/scripts/observability.py`. If `CLAUDE_PLUGIN_ROOT` is empty, find it with
`find ~/.claude/plugins -path '*fantastic-seven*/scripts/observability.py' | head -1`.

Argument: `$ARGUMENTS` (empty means a full setup).

- `status`: run `python3 <script> status` and report the result.
- `up` / `down`: run `python3 <script> up` or `down`. These only start or stop the local containers.
- `off`: run `python3 <script> disable`, then tell the user to restart Claude Code.
- `on`, or no argument: the full setup below.

## Full setup

1. Check Docker with `docker info`. If it isn't running, tell the user to start Docker and stop.
2. Run `python3 <script> up`. The first start downloads the image (about 1 GB). Ports bind to localhost only.
3. Run `python3 <script> status`. If the export is already on, show the Grafana link and stop.
4. **Ask before changing settings.** Turning the export on writes environment variables into the user's
   `~/.claude/settings.json`; Claude Code ignores them in a project's settings. Explain, then ask for an explicit yes:
   - it applies to **every** Claude Code session on this machine, not only this project
   - data goes only to `localhost:4317`; prompt text and tool content stay redacted
   - a backup is written to `~/.claude/settings.json.bak-fantastic-seven`, and `/observability off` undoes it
   - when the stack is down, the export fails quietly in the background
   Never run `enable` without that yes.
5. After the yes, run `python3 <script> enable` and report its message. If it says "Not changed", the user already sends
   telemetry somewhere else: show which values conflict and leave them alone.
6. Tell the user to restart Claude Code, then open http://localhost:3000/d/fantastic-seven-claude-code.

Mention once that Claude Code reports agents from non-official plugins as `custom`, so per-agent cost for the
FantasticSeven agents is on `/dashboard`; Grafana covers totals, models, tools, permission decisions, errors and traces.
