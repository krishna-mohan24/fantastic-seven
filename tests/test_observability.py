import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import observability as obs  # noqa: E402


class SettingsTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = Path(self.dir.name, "settings.json")

    def tearDown(self):
        self.dir.cleanup()

    def test_enable_keeps_other_settings_and_backs_up(self):
        self.path.write_text(json.dumps({"model": "opus", "env": {"FOO": "1"}}))
        obs.enable(self.path)
        data = json.loads(self.path.read_text())
        self.assertEqual(data["model"], "opus")
        self.assertEqual(data["env"]["FOO"], "1")
        self.assertEqual(data["env"]["OTEL_TRACES_EXPORTER"], "otlp")
        self.assertTrue(Path(self.dir.name, "settings.json.bak-fantastic-seven").exists())

    def test_disable_removes_only_its_own_values(self):
        self.path.write_text(json.dumps({"env": {"FOO": "1"}}))
        obs.enable(self.path)
        obs.disable(self.path)
        self.assertEqual(json.loads(self.path.read_text()), {"env": {"FOO": "1"}})

    def test_enable_refuses_to_overwrite_a_different_backend(self):
        self.path.write_text(json.dumps({"env": {"OTEL_EXPORTER_OTLP_ENDPOINT": "https://corp:4317"}}))
        msg = obs.enable(self.path)
        self.assertIn("Not changed", msg)
        self.assertEqual(json.loads(self.path.read_text())["env"], {"OTEL_EXPORTER_OTLP_ENDPOINT": "https://corp:4317"})

    def test_broken_settings_are_never_overwritten(self):
        self.path.write_text("{ not json")
        with self.assertRaises(ValueError):
            obs.enable(self.path)
        self.assertEqual(self.path.read_text(), "{ not json")

    def test_dashboard_queries_match_claude_code_metric_names(self):
        dash = Path(__file__).resolve().parents[1] / "observability" / "grafana" / "claude-code.json"
        text = dash.read_text()
        for name in ("claude_code_cost_usage_USD_total", "claude_code_token_usage_tokens_total"):
            self.assertIn(name, text)


if __name__ == "__main__":
    unittest.main()
