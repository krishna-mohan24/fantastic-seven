import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import dashboard  # noqa: E402

EVENTS = [
    {"ts": "2026-01-05T10:00:00+00:00", "type": "node", "from": None, "to": "setup", "story": None},
    {"ts": "2026-01-05T10:01:00+00:00", "type": "node", "from": "setup", "to": "build", "story": "s01"},
    {"ts": "2026-01-05T10:01:05+00:00", "type": "agent_start", "agent": "ai-engineer", "agent_id": "a1"},
    {"ts": "2026-01-05T10:06:05+00:00", "type": "agent_stop", "agent": "ai-engineer", "agent_id": "a1",
     "outcome": "DONE", "summary": "DONE: t01 <script>alert(1)</script>",
     "tokens": {"claude-opus-5-5": {"input": 100, "output": 50}}, "cost_usd": 1.5},
    {"ts": "2026-01-05T10:07:00+00:00", "type": "agent_start", "agent": "qa-eval-engineer", "agent_id": "a2"},
    {"ts": "2026-01-05T10:09:00+00:00", "type": "agent_stop", "agent": "qa-eval-engineer", "agent_id": "a2",
     "outcome": "FAIL", "summary": "FAIL", "tokens": {}, "cost_usd": 0.5},
    {"ts": "2026-01-05T10:10:00+00:00", "type": "gate_asked", "tool_use_id": "g1", "reason": "push code", "command": "git push"},
    {"ts": "2026-01-05T10:10:30+00:00", "type": "gate_approved", "tool_use_id": "g1"},
    {"ts": "2026-01-05T10:11:00+00:00", "type": "question_asked", "id": "q1", "agent": "ai-engineer", "text": "Which currency?"},
    {"ts": "2026-01-05T10:13:00+00:00", "type": "question_answered", "id": "q1", "answered_by": "product-owner"},
    {"ts": "2026-01-05T10:14:00+00:00", "type": "agent_start", "agent": "ai-engineer", "agent_id": "a3"},
]
STATE = {"node": "fix", "story": "s01", "stories": {"s01": {"title": "Triage", "state": "fix", "qa_rounds": 1},
                                                   "s02": {"title": "Reply", "state": "accepted"}}}
NOW = datetime(2026, 1, 5, 10, 20, tzinfo=timezone.utc)


class SummaryTest(unittest.TestCase):
    def test_numbers(self):
        s = dashboard.summarize(EVENTS, STATE, now=NOW)
        self.assertEqual(s["cost"], 2.0)
        self.assertEqual(s["tokens"], 150)
        self.assertEqual((s["qa_pass"], s["qa_total"]), (0, 1))
        self.assertEqual((s["stories_done"], s["stories_total"]), (1, 2))
        self.assertEqual(s["open_questions"], 0)
        self.assertEqual(s["cost_story"], {"s01": 2.0})
        self.assertTrue(s["gates"][0]["approved"])
        self.assertEqual([r["outcome"] for r in s["runs"]], ["DONE", "FAIL", "running"])
        self.assertTrue({"setup", "build", "fix"} <= s["visited"])
        self.assertTrue(s["running"])

    def test_render_escapes_agent_text_and_marks_current_node(self):
        html = dashboard.render(dashboard.summarize(EVENTS, STATE, now=NOW))
        self.assertNotIn("<script>alert(1)", html)
        self.assertIn('class="node current"', html)
        self.assertIn("location.reload", html)  # still running, so it refreshes

    def test_empty_project(self):
        html = dashboard.render(dashboard.summarize([], {}, now=NOW))
        self.assertIn("No agent has run yet", html)
        self.assertNotIn("location.reload", html)


class ScriptTest(unittest.TestCase):
    def test_writes_dashboard_and_skips_bad_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            tel = Path(tmp, "factory", "telemetry")
            tel.mkdir(parents=True)
            tel.joinpath("events.jsonl").write_text("\n".join(json.dumps(e) for e in EVENTS) + "\nnot json\n")
            Path(tmp, "factory", "state.json").write_text(json.dumps(STATE))
            run = subprocess.run([sys.executable, str(ROOT / "scripts" / "dashboard.py"), tmp, "--no-open"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("Agent timeline", Path(tmp, "factory", "dashboard.html").read_text())

    def test_refuses_outside_a_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, str(ROOT / "scripts" / "dashboard.py"), tmp, "--no-open"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 1)


if __name__ == "__main__":
    unittest.main()
