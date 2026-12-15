import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_names import branch_errors, title_errors  # noqa: E402


class NamesTest(unittest.TestCase):
    def test_good_names(self):
        for b in ["feat/s03-triage-inbox", "infra/cloudrun-terraform", "ci/factory-checks", "main", "dependabot/pip/x"]:
            self.assertEqual(branch_errors(b), [], b)
        for t in ["✨ feat(agents): add supervisor graph", "🏗️ infra(infra): add cloud run module",
                  "🏗 infra(infra): add cloud run module", "♻️ refactor(plugin): use the opus alias"]:
            self.assertEqual(title_errors(t), [], t)

    def test_bad_names(self):
        for b in ["Feat/x", "feature/x", "feat/X-y", "feat/a_b", "feat/" + "a" * 50, "feat/✨-x"]:
            self.assertTrue(branch_errors(b), b)
        for t in ["feat(agents): add x", "🐛 feat(agents): add x", "✨ feat(agents): add x.", "✨ feature(x): y",
                  "✨ feat: add x"]:
            self.assertTrue(title_errors(t), t)


if __name__ == "__main__":
    unittest.main()
