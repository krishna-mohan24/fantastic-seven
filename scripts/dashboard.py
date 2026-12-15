#!/usr/bin/env python3
"""Build factory/dashboard.html from factory/telemetry/events.jsonl and factory/state.json.

Usage: dashboard.py [project-root] [--no-open]
Python standard library only. The page is self-contained: no server, no network, no external files.
"""
import json
import sys
import webbrowser
from collections import defaultdict
from datetime import datetime, timezone
from html import escape
from pathlib import Path

AGENTS = ["product-owner", "architect", "ai-engineer", "backend-engineer",
          "ui-ux-engineer", "qa-eval-engineer", "devops-engineer"]
FINISHED = {"accepted", "done", "pr_ready"}

# The /build state graph: node id -> (label, column, row). Edges follow docs/design.md.
NODES = {
    "gate": ("docs approved?", 1, 0), "setup": ("setup", 1, 1), "pick": ("pick story", 1, 2),
    "build": ("build", 1, 3), "answer": ("PO / Architect answer", 0, 3), "ask": ("ask the user", 0, 4),
    "qa": ("QA", 1, 4), "fix": ("route fixes", 1, 5), "pr": ("PR ready", 2, 4),
    "integrate": ("integrate + final QA", 3, 2), "accept": ("acceptance", 3, 3),
    "release": ("release summary", 3, 4), "deploy": ("deploy + smoke", 3, 5),
    "smoke_ask": ("ask: roll back?", 2, 6), "docs": ("README, pitch, demo", 3, 6), "done": ("done", 3, 7),
}
EDGES = [("gate", "setup"), ("setup", "pick"), ("pick", "build"), ("build", "qa"), ("qa", "pr"),
         ("pr", "pick"), ("qa", "fix"), ("fix", "qa"), ("fix", "ask"), ("build", "answer"),
         ("answer", "build"), ("answer", "ask"), ("ask", "build"), ("pick", "integrate"),
         ("integrate", "accept"), ("accept", "release"), ("release", "deploy"), ("deploy", "smoke_ask"),
         ("deploy", "docs"), ("docs", "done")]
OUTCOME_STATUS = {"DONE": "good", "PASS": "good", "ANSWER": "good", "BLOCKED": "warning",
                  "UNKNOWN": "warning", "FAIL": "serious", "FAILED": "critical", "UNKNOWN_REPLY": "serious"}
STATUS_ICON = {"good": "✓", "warning": "!", "serious": "▲", "critical": "✕", "running": "●"}


def parse_ts(value):
    try:
        ts = datetime.fromisoformat(value)
        return ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def load(root: Path):
    events, state = [], {}
    log = root / "factory" / "telemetry" / "events.jsonl"
    if log.exists():
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict) and parse_ts(event.get("ts")):
                events.append(event)
    try:
        state = json.loads((root / "factory" / "state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    return events, state if isinstance(state, dict) else {}


def summarize(events, state, now=None):
    times = [parse_ts(e["ts"]) for e in events]
    # The page only changes when an event arrives, so "now" is the last event; a stale run can't stretch the timeline.
    last = max(times) if times else None
    generated = now or datetime.now(timezone.utc)
    now = last or generated
    runs, open_runs = [], {}
    cost_agent, cost_story, tokens_agent = defaultdict(float), defaultdict(float), defaultdict(int)
    visited, gates, questions = set(), {}, {}
    story = None
    for e in events:
        kind, ts = e.get("type"), parse_ts(e["ts"])
        if kind == "node":
            visited.update(n for n in (e.get("from"), e.get("to")) if n)
            story = e.get("story") or story
        elif kind in ("task", "story") and e.get("story"):
            story = e["story"]
        elif kind == "agent_start":
            # shortcut: cost goes to the story that was current when the agent started; exact if /build runs one story at a time
            open_runs[e.get("agent_id")] = {"agent": e.get("agent"), "start": ts, "story": story}
        elif kind == "agent_stop":
            run = open_runs.pop(e.get("agent_id"), None) or {"agent": e.get("agent"), "start": ts, "story": story}
            tokens = sum(sum(t.values()) for t in (e.get("tokens") or {}).values())
            usd = float(e.get("cost_usd") or 0)
            run.update(end=ts, outcome=e.get("outcome"), summary=e.get("summary", ""), cost=usd, tokens=tokens)
            runs.append(run)
            cost_agent[run["agent"]] += usd
            tokens_agent[run["agent"]] += tokens
            cost_story[run["story"] or "no story"] += usd
        elif kind == "gate_asked":
            gates[e.get("tool_use_id")] = {"ts": ts, "reason": e.get("reason", ""), "command": e.get("command", ""),
                                           "approved": False}
        elif kind == "gate_approved" and e.get("tool_use_id") in gates:
            gates[e["tool_use_id"]]["approved"] = True
        elif kind == "question_asked":
            questions[e.get("id")] = {**e, "asked": ts}
        elif kind == "question_answered":
            questions.setdefault(e.get("id"), {**e, "asked": None}).update(answered=ts, answered_by=e.get("answered_by"))
    for run in open_runs.values():
        runs.append({**run, "end": None, "outcome": "running", "summary": "still running", "cost": 0.0, "tokens": 0})
    for q in state.get("questions") or []:  # the checkpoint is the truth for questions asked before telemetry existed
        questions.setdefault(q.get("id"), {**q, "asked": parse_ts(q.get("asked_at")),
                                           "answered": parse_ts(q.get("answered_at"))})

    stories = state.get("stories") or {}
    qa = [r for r in runs if r["agent"] == "qa-eval-engineer" and r["outcome"] in ("PASS", "FAIL")]
    node = state.get("node")
    return {
        "node": node, "story": state.get("story"), "visited": visited | ({node} if node else set()),
        "running": bool(events) and node != "done",
        "start": min(times) if times else None, "end": last,
        "cost": sum(cost_agent.values()), "tokens": sum(tokens_agent.values()),
        "stories_done": sum(1 for s in stories.values() if s.get("state") in FINISHED), "stories_total": len(stories),
        "qa_pass": sum(r["outcome"] == "PASS" for r in qa), "qa_total": len(qa),
        "open_questions": sum(1 for q in questions.values() if not q.get("answered_by")),
        "runs": runs, "cost_agent": dict(cost_agent), "tokens_agent": dict(tokens_agent), "cost_story": dict(cost_story),
        "stories": stories, "evals": state.get("evals") or {}, "gates": list(gates.values()),
        "questions": list(questions.values()), "now": now, "generated": generated,
    }


# ---------------------------------------------------------------- rendering

def money(v):
    return f"${v:,.2f}" if v >= 0.01 or v == 0 else f"${v:.4f}"


def duration(seconds):
    seconds = int(max(seconds, 0))
    h, m = divmod(seconds // 60, 60)
    return f"{h}h {m}m" if h else f"{m}m {seconds % 60}s" if m else f"{seconds}s"


def clock(ts):
    return ts.astimezone().strftime("%H:%M:%S") if ts else "—"


def badge(status, label):
    return f'<span class="badge s-{status}"><span aria-hidden="true">{STATUS_ICON[status]}</span> {escape(label)}</span>'


def tile(label, value, note=""):
    return f'<div class="tile"><div class="t-label">{label}</div><div class="t-value">{value}</div><div class="t-note">{note}</div></div>'


def graph_svg(s):
    w, h, cw, rh = 150, 38, 172, 62
    pos = {k: (cw * c + cw / 2, rh * r + rh / 2) for k, (_, c, r) in NODES.items()}
    out = []
    for a, b in EDGES:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        dx, dy = x2 - x1, y2 - y1
        t = min((w / 2 + 4) / abs(dx) if dx else 9e9, (h / 2 + 4) / abs(dy) if dy else 9e9)
        out.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2 - dx * t:.0f}" y2="{y2 - dy * t:.0f}" marker-end="url(#arrow)"/>')
    for key, (label, _, _) in NODES.items():
        x, y = pos[key]
        cls = "current" if key == s["node"] else "visited" if key in s["visited"] else ""
        tip = f"{label}: " + ("current step" if cls == "current" else "visited" if cls else "not reached yet")
        out.append(f'<g class="node {cls}" data-tip="{escape(tip)}" tabindex="0"><rect x="{x - w / 2:.0f}" y="{y - h / 2:.0f}" '
                   f'width="{w}" height="{h}" rx="8"/><text x="{x:.0f}" y="{y + 4:.0f}">{escape(label)}</text></g>')
    return (f'<svg class="graph" viewBox="0 0 {cw * 4} {rh * 8}" role="img" aria-label="Build state graph, current step: '
            f'{escape(str(s["node"] or "not started"))}"><defs><marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4" '
            f'markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L8,4 L0,8 z"/></marker></defs>{"".join(out)}</svg>')


def timeline_svg(s):
    runs = s["runs"]
    if not runs:
        return '<p class="empty">No agent has run yet. Agents appear here once /build starts them.</p>'
    agents = [a for a in AGENTS if any(r["agent"] == a for r in runs)] + \
             sorted({r["agent"] for r in runs} - set(AGENTS))
    t0 = min(r["start"] for r in runs)
    t1 = max((r["end"] or s["now"]) for r in runs)
    span = max((t1 - t0).total_seconds(), 1)
    left, width, row = 170, 1000, 34
    x = lambda ts: left + (ts - t0).total_seconds() / span * width
    out = []
    for i in range(5):
        tx = left + width * i / 4
        out.append(f'<line class="grid" x1="{tx:.0f}" y1="0" x2="{tx:.0f}" y2="{row * len(agents)}"/>'
                   f'<text class="tick" x="{tx:.0f}" y="{row * len(agents) + 16}">{duration(span * i / 4)}</text>')
    for i, agent in enumerate(agents):
        out.append(f'<text class="row-label" x="{left - 12}" y="{i * row + 21}">{escape(agent)}</text>')
        for r in (r for r in runs if r["agent"] == agent):
            end = r["end"] or s["now"]
            status = "running" if r["outcome"] == "running" else OUTCOME_STATUS.get(r["outcome"], "serious")
            x1, x2 = x(r["start"]), max(x(end), x(r["start"]) + 6)
            tip = (f'{agent} · {r["outcome"]} · {duration((end - r["start"]).total_seconds())} · {money(r["cost"])}'
                   f'{" · " + r["summary"] if r["summary"] else ""}')
            out.append(f'<rect class="bar s-{status}" x="{x1:.1f}" y="{i * row + 6}" width="{x2 - x1:.1f}" height="18" '
                       f'rx="4" data-tip="{escape(tip)}" tabindex="0"/>')
    return (f'<svg class="timeline" viewBox="0 0 {left + width + 50} {row * len(agents) + 24}" role="img" '
            f'aria-label="Agent timeline; the table below lists every run">{"".join(out)}</svg>')


def bars(values, fmt, empty):
    if not values:
        return f'<p class="empty">{empty}</p>'
    top = max(values.values()) or 1
    rows = "".join(
        f'<div class="hbar" data-tip="{escape(k)}: {fmt(v)}"><span class="hb-label">{escape(k)}</span>'
        f'<span class="hb-track"><span class="hb-fill" style="width:{max(v / top * 100, 0.5):.1f}%"></span></span>'
        f'<span class="hb-value">{fmt(v)}</span></div>'
        for k, v in sorted(values.items(), key=lambda kv: -kv[1]))
    return f'<div class="hbars">{rows}</div>'


def table(head, rows, empty):
    if not rows:
        return f'<p class="empty">{empty}</p>'
    th = "".join(f"<th>{h}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def render(s):
    elapsed = duration((s["end"] - s["start"]).total_seconds()) if s["start"] else "—"
    qa_rate = f'{s["qa_pass"] / s["qa_total"]:.0%}' if s["qa_total"] else "—"
    tiles = "".join([
        tile("Cost (estimate)", money(s["cost"]), "from agent transcripts"),
        tile("Tokens", f'{s["tokens"]:,}', "input, output and cache"),
        tile("Elapsed", elapsed, "running" if s["running"] else "finished" if s["node"] == "done" else ""),
        tile("Stories done", f'{s["stories_done"]} / {s["stories_total"]}', ""),
        tile("QA pass rate", qa_rate, f'{s["qa_pass"]} of {s["qa_total"]} QA runs'),
        tile("Open questions", str(s["open_questions"]), "waiting for an answer"),
    ])
    run_rows = [[escape(r["agent"]), clock(r["start"]),
                 duration(((r["end"] or s["now"]) - r["start"]).total_seconds()),
                 badge("running" if r["outcome"] == "running" else OUTCOME_STATUS.get(r["outcome"], "serious"), r["outcome"]),
                 money(r["cost"]), f'{r["tokens"]:,}', escape(r["summary"])] for r in s["runs"]]
    story_rows = [[escape(k), escape(str(v.get("title", ""))), escape(str(v.get("state", ""))), str(v.get("qa_rounds", 0))]
                  for k, v in s["stories"].items()]
    ev = s["evals"]
    eval_rows = [[escape(str(k)), escape(str(v))] for k, v in ev.items()]
    q_rows = []
    for q in s["questions"]:
        waited = duration((q["answered"] - q["asked"]).total_seconds()) if q.get("answered") and q.get("asked") else "—"
        status = badge("good", "answered") if q.get("answered_by") else badge("warning", "open")
        q_rows.append([escape(str(q.get("agent", ""))), escape(str(q.get("text", q.get("question", "")))),
                       escape(str(q.get("answered_by") or "")), waited, status])
    g_rows = [[clock(g["ts"]), escape(g["reason"]), f'<code>{escape(g["command"])}</code>',
               badge("good", "approved") if g["approved"] else badge("warning", "declined or pending")] for g in s["gates"]]
    refresh = "<script>setTimeout(()=>{sessionStorage.f7y=scrollY;location.reload()},5000)</script>" if s["running"] else ""
    return TEMPLATE.format(
        updated=s["generated"].astimezone().strftime("%Y-%m-%d %H:%M:%S"),
        live=badge("running", "live, refreshes every 5s") if s["running"] else "",
        tiles=tiles, graph=graph_svg(s), timeline=timeline_svg(s),
        node=escape(str(s["node"] or "not started")), story=escape(str(s["story"] or "—")),
        runs=table(["Agent", "Started", "Duration", "Outcome", "Cost", "Tokens", "Summary"], run_rows, "No runs yet."),
        cost_agent=bars(s["cost_agent"], money, "No cost recorded yet."),
        cost_story=bars(s["cost_story"], money, "No cost recorded yet."),
        stories=table(["Story", "Title", "State", "QA rounds"], story_rows, "No stories yet: /build writes them to factory/state.json."),
        evals=table(["Metric", "Value"], eval_rows, "No eval scores yet."),
        questions=table(["Agent", "Question", "Answered by", "Waited", "Status"], q_rows, "No questions so far."),
        gates=table(["Time", "Action", "Command", "Your decision"], g_rows, "No gated actions so far."),
        refresh=refresh, legend=LEGEND,
    )


TEMPLATE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FantasticSeven dashboard</title>
<style>
:root{{color-scheme:light;--page:#f9f9f9;--surface:#fff;--ink:#191919;--ink2:#666;--grid:#e7e7e7;--axis:#c2c2c2;
--ring:rgba(11,11,11,.10);--series:#257de0;--good:#0aac23;--warning:#fbb315;--serious:#f18a59;--critical:#dc3c3d;--current-ink:#fff}}
@media (prefers-color-scheme:dark){{:root{{color-scheme:dark;--page:#0b0b0b;--surface:#191919;--ink:#efefef;--ink2:#9c9c9c;
--grid:#303030;--axis:#474747;--ring:rgba(255,255,255,.10);--series:#338ced}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--page);color:var(--ink);font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}}
header{{display:flex;flex-wrap:wrap;gap:12px;align-items:baseline;padding:20px 24px 4px}}h1{{font-size:20px;margin:0}}
.sub{{color:var(--ink2)}}main{{padding:12px 24px 40px;display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(420px,1fr))}}
section{{background:var(--surface);border:1px solid var(--ring);border-radius:12px;padding:16px 18px}}
section.wide{{grid-column:1/-1}}h2{{font-size:15px;margin:0 0 10px}}
.tiles{{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}}
.tile{{background:var(--surface);border:1px solid var(--ring);border-radius:12px;padding:14px 16px}}
.t-label,.t-note{{color:var(--ink2);font-size:12px}}.t-value{{font-size:26px;font-weight:600}}
svg{{width:100%;height:auto;display:block}}
.graph line{{stroke:var(--axis);stroke-width:1.5}}.graph marker path{{fill:var(--axis)}}
.node rect{{fill:var(--surface);stroke:var(--axis);stroke-width:1.5}}.node text{{fill:var(--ink2);font-size:12px;text-anchor:middle}}
.node.visited rect{{stroke:var(--series)}}.node.visited text{{fill:var(--ink)}}
.node.current rect{{fill:var(--series);stroke:var(--series);stroke-width:3}}.node.current text{{fill:var(--current-ink);font-weight:600}}
.timeline .grid{{stroke:var(--grid)}}.tick{{fill:var(--ink2);font-size:11px;text-anchor:middle;font-variant-numeric:tabular-nums}}
.row-label{{fill:var(--ink);font-size:12px;text-anchor:end}}
.bar{{stroke:var(--surface);stroke-width:2}}.s-good{{fill:var(--good)}}.s-warning{{fill:var(--warning)}}
.s-serious{{fill:var(--serious)}}.s-critical{{fill:var(--critical)}}.s-running{{fill:var(--series)}}
.hbars{{display:grid;gap:6px}}.hbar{{display:grid;grid-template-columns:140px 1fr 80px;gap:10px;align-items:center}}
.hb-label{{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}.hb-track{{height:14px}}
.hb-fill{{display:block;height:100%;background:var(--series);border-radius:0 4px 4px 0}}
.hb-value{{text-align:right;font-variant-numeric:tabular-nums;color:var(--ink2)}}
.table-wrap{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:13px}}
th{{text-align:left;color:var(--ink2);font-weight:500;border-bottom:1px solid var(--axis);padding:6px 8px}}
td{{border-bottom:1px solid var(--grid);padding:6px 8px;vertical-align:top;font-variant-numeric:tabular-nums}}
.badge{{display:inline-flex;gap:4px;align-items:center;white-space:nowrap;color:var(--ink);background:none}}
.badge span{{display:inline-grid;place-items:center;width:16px;height:16px;border-radius:50%;font-size:10px;color:#fff}}
.badge.s-good span{{background:var(--good)}}.badge.s-warning span{{background:var(--warning);color:#0b0b0b}}
.badge.s-serious span{{background:var(--serious)}}.badge.s-critical span{{background:var(--critical)}}.badge.s-running span{{background:var(--series)}}
.empty{{color:var(--ink2);margin:0}}details summary{{cursor:pointer;color:var(--ink2);margin-top:10px}}code{{font-size:12px}}
.legend{{display:flex;flex-wrap:wrap;gap:14px;color:var(--ink2);font-size:12px;margin-top:8px}}
#tip{{position:fixed;pointer-events:none;background:var(--surface);color:var(--ink);border:1px solid var(--ring);
border-radius:8px;padding:6px 10px;font-size:12px;max-width:360px;box-shadow:0 4px 16px rgba(0,0,0,.15);display:none;z-index:9}}
[data-tip]:focus{{outline:2px solid var(--series);outline-offset:2px}}
@media (forced-colors:active){{.hb-fill,.bar,.node.current rect{{forced-color-adjust:none}}}}
</style></head><body>
<header><h1>FantasticSeven</h1><span class="sub">factory dashboard · updated {updated}</span>{live}</header>
<main>
<div class="tiles wide" style="grid-column:1/-1">{tiles}</div>
<section><h2>Build state graph</h2><p class="sub">Current step: <strong>{node}</strong> · story {story}</p>{graph}
<div class="legend"><span>■ filled: current step</span><span>□ blue outline: visited</span><span>□ gray: not reached</span></div></section>
<section><h2>Cost by agent</h2>{cost_agent}<h2 style="margin-top:18px">Cost by story</h2>{cost_story}</section>
<section class="wide"><h2>Agent timeline</h2>{timeline}
<div class="legend">{legend}</div>
<details><summary>Table view</summary>{runs}</details></section>
<section><h2>Quality: stories and QA rounds</h2>{stories}<h2 style="margin-top:18px">Evals</h2>{evals}</section>
<section><h2>Questions</h2>{questions}</section>
<section class="wide"><h2>Gates: actions that needed your go</h2>{gates}</section>
</main><div id="tip" role="tooltip"></div>
<script>
const tip=document.getElementById('tip');
function show(e){{const t=e.target.closest('[data-tip]');if(!t){{tip.style.display='none';return}}
tip.textContent=t.dataset.tip;tip.style.display='block';const r=e.clientX!==undefined&&e.type!=='focusin'?{{x:e.clientX,y:e.clientY}}:
(b=>({{x:b.left+b.width/2,y:b.top}}))(t.getBoundingClientRect());
tip.style.left=Math.min(r.x+12,innerWidth-tip.offsetWidth-8)+'px';tip.style.top=Math.max(r.y-tip.offsetHeight-12,8)+'px'}}
document.addEventListener('mousemove',show);document.addEventListener('focusin',show);
document.addEventListener('mouseleave',()=>tip.style.display='none');
if(sessionStorage.f7y){{scrollTo(0,+sessionStorage.f7y);delete sessionStorage.f7y}}
</script>{refresh}
</body></html>
"""
LEGEND = "".join(badge(s, l) for s, l in [("good", "done / pass"), ("warning", "blocked"), ("serious", "QA fail"),
                                           ("critical", "failed"), ("running", "running")])


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    root = Path(args[0] if args else ".").resolve()
    if not (root / "factory").is_dir():
        print(f"No factory/ folder in {root}. Run /product first, or pass the project folder.", file=sys.stderr)
        return 1
    out = root / "factory" / "dashboard.html"
    html = render(summarize(*load(root)))
    tmp = out.with_suffix(".tmp")
    tmp.write_text(html, encoding="utf-8")
    tmp.replace(out)  # atomic swap, so an auto-refreshing page never reads half a file
    print(out)
    if "--no-open" not in argv:
        webbrowser.open(out.as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
