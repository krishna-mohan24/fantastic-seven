import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))
import telemetry  # noqa: E402


def call(data):
    sys.stdin = io.StringIO(json.dumps(data))
    telemetry.main()


class TelemetryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "factory").mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def events(self):
        log = self.root / "factory" / "telemetry" / "events.jsonl"
        return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []

    def test_subagent_stop_records_outcome_and_deduped_cost(self):
        session = self.root / "sess.jsonl"
        sub = self.root / "sess" / "subagents"
        sub.mkdir(parents=True)
        usage = {"input_tokens": 1000, "output_tokens": 1000, "cache_read_input_tokens": 0,
                 "cache_creation": {"ephemeral_5m_input_tokens": 0, "ephemeral_1h_input_tokens": 0}}
        line = json.dumps({"type": "assistant", "message": {"id": "m1", "model": "claude-opus-5-5", "usage": usage}})
        (sub / "agent-a1.jsonl").write_text(line + "\n" + line + "\n")  # same message logged twice
        call({"hook_event_name": "SubagentStop", "agent_type": "fantastic-seven:ai-engineer", "agent_id": "a1",
              "transcript_path": str(session), "cwd": str(self.root),
              "last_assistant_message": "Built the graph.\nDONE: t07 graph with approval interrupt"})
        (e,) = self.events()
        self.assertEqual((e["type"], e["agent"], e["outcome"]), ("agent_stop", "ai-engineer", "DONE"))
        self.assertAlmostEqual(e["cost_usd"], (1000 * 4 + 1000 * 20) / 1e6)

    def test_other_agents_and_folders_ignored(self):
        call({"hook_event_name": "SubagentStart", "agent_type": "Explore", "agent_id": "x", "cwd": str(self.root)})
        call({"hook_event_name": "SubagentStart", "agent_type": "fantastic-seven:qa-eval-engineer",
              "agent_id": "y", "cwd": "/"})
        self.assertEqual(self.events(), [])

    def test_state_changes_become_events(self):
        state = self.root / "factory" / "state.json"
        write = {"hook_event_name": "PostToolUse", "tool_name": "Write", "cwd": str(self.root),
                 "tool_input": {"file_path": str(state)}}
        state.write_text(json.dumps({"node": "build", "tasks": {"t1": {"owner": "ai", "state": "running"}}}))
        call(write)
        state.write_text(json.dumps({"node": "qa", "tasks": {"t1": {"owner": "ai", "state": "done"}},
                                     "questions": [{"id": "q1", "text": "Refund limit?", "answered_by": None}]}))
        call(write)
        types = [e["type"] for e in self.events()]
        self.assertEqual(types, ["node", "task", "node", "task", "question_asked"])

    def test_gate_approval_is_linked(self):
        telemetry.emit(str(self.root), {"type": "gate_asked", "tool_use_id": "tu1", "reason": "push"})
        call({"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_use_id": "tu1", "cwd": str(self.root),
              "tool_input": {"command": "git push"}})
        call({"hook_event_name": "PostToolUse", "tool_name": "Bash", "tool_use_id": "tu2", "cwd": str(self.root),
              "tool_input": {"command": "ls"}})
        self.assertEqual([e["type"] for e in self.events()], ["gate_asked", "gate_approved"])


if __name__ == "__main__":
    unittest.main()
