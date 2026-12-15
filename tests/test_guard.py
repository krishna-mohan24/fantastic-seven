import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hooks"))
import guard  # noqa: E402

ASK = [
    "git push", "git push origin main", "cd app && git push -u origin feat/x", "git -C repo push",
    "terraform apply -auto-approve", "terraform -chdir=infra destroy", "tofu apply",
    "make deploy", "make destroy",
    "gcloud run deploy api --image x", "az containerapp update -n api", "aws ecs update-service --cluster c",
    "flyctl deploy", "railway up", "vercel --prod", "kubectl apply -f k8s/", "helm upgrade api ./chart",
    "docker push ghcr.io/me/api:1", "gh workflow run deploy.yml", "gh secret set API_KEY",
    "gcloud secrets versions add key", "aws secretsmanager put-secret-value --secret-id x",
    "uv run alembic upgrade head",
]
PASS = [
    "git status", "git commit -m 'push button'", "git pull", "terraform plan", "terraform validate",
    "make up", "make test", "docker compose up -d", "docker build .", "kubectl get pods",
    "gh pr create --title x", "uv run pytest", "echo hello",
    "docker compose exec api alembic upgrade head", "DATABASE_URL=sqlite:///x.db alembic upgrade head",
]


def run(command: str) -> str:
    sys.stdin = io.StringIO(json.dumps({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": "/nonexistent"}))
    out = io.StringIO()
    with redirect_stdout(out):
        guard.main()
    return out.getvalue()


class GuardTest(unittest.TestCase):
    def test_controlled_commands_ask(self):
        for command in ASK:
            with self.subTest(command=command):
                decision = json.loads(run(command))["hookSpecificOutput"]
                self.assertEqual(decision["permissionDecision"], "ask")

    def test_safe_commands_pass(self):
        for command in PASS:
            with self.subTest(command=command):
                self.assertEqual(run(command), "")

    def test_other_tools_ignored(self):
        sys.stdin = io.StringIO(json.dumps({"tool_name": "Write", "tool_input": {"file_path": "git push"}}))
        out = io.StringIO()
        with redirect_stdout(out):
            guard.main()
        self.assertEqual(out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
