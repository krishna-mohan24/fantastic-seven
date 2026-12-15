#!/usr/bin/env python3
"""PreToolUse guard: any command that changes a shared or live environment asks the user first.

Reads the hook input (JSON) on stdin. For a controlled command it prints an "ask" decision,
whatever the agent's prompt says. Everything else passes through untouched.
"""
import json
import re
import sys
from pathlib import Path

# Within one shell segment: no ; | & between the tool name and the risky verb.
SEG = r"[^;|&\n]*"

RULES = [
    ("push code to a remote repository", r"\bgit(\s+(-[cC]\s+\S+|--?[\w-]+(=\S+)?))*\s+push\b"),
    ("apply or destroy infrastructure", rf"\b(terraform|tofu|pulumi)\b{SEG}\b(apply|destroy|up)\b"),
    ("deploy or destroy through make", rf"\bmake\b{SEG}\b(deploy|destroy|release)\b"),
    ("deploy to Google Cloud", rf"\bgcloud\b{SEG}\b(deploy|services\s+update|services\s+delete)\b"),
    ("deploy to Azure", rf"\baz\b{SEG}\b(containerapp|webapp|functionapp|deployment)\b{SEG}\b(create|update|up|deploy|delete)\b"),
    ("deploy to AWS", rf"\baws\b{SEG}\b(ecs\s+update-service|apprunner\s+\S+|cloudformation\s+deploy|lambda\s+update-function-code|deploy)\b"),
    ("deploy to a hosting platform", rf"\b(flyctl|fly)\s+deploy\b|\brailway\s+up\b|\brender\b{SEG}\bdeploy\b|\bvercel\b|\bnetlify\b{SEG}\bdeploy\b"),
    ("change a Kubernetes cluster", rf"\bkubectl\b{SEG}\b(apply|delete|rollout|scale|set)\b|\bhelm\b{SEG}\b(install|upgrade|uninstall|rollback)\b"),
    ("push a container image", r"\b(docker|podman)\s+(image\s+)?push\b"),
    ("trigger a GitHub workflow or release", rf"\bgh\b{SEG}\b(workflow\s+run|release\s+create)\b"),
    ("change cloud or CI secrets", rf"\b(gcloud\b{SEG}\bsecrets|az\b{SEG}\bkeyvault|aws\b{SEG}\b(secretsmanager|ssm\s+put-parameter)|gh\b{SEG}\bsecret\s+(set|delete|remove)|kubectl\b{SEG}\bcreate\s+secret|doppler\b{SEG}\bsecrets\s+set|vault\b{SEG}\bkv\s+put)\b"),
]

MIGRATION = rf"\balembic\b{SEG}\b(upgrade|downgrade)\b"
# shortcut: a migration counts as local only when the command itself names a local target; a .env pointing at a deployed DB still asks.
LOCAL_DB = r"docker\s+compose|sqlite|localhost|127\.0\.0\.1"


def reason_for(command: str) -> str | None:
    for reason, pattern in RULES:
        if re.search(pattern, command, re.IGNORECASE):
            return reason
    if re.search(MIGRATION, command, re.IGNORECASE) and not re.search(LOCAL_DB, command, re.IGNORECASE):
        return "run a database migration that may target a deployed database"
    return None


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    if data.get("tool_name") != "Bash":
        return
    command = (data.get("tool_input") or {}).get("command") or ""
    reason = reason_for(command)
    if not reason:
        return
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"FantasticSeven control: this would {reason}. It needs your explicit go.",
        }
    }))
    try:  # record the gate for the dashboard; never block the decision on telemetry
        sys.path.insert(0, str(Path(__file__).parent))
        import telemetry
        telemetry.emit(data.get("cwd"), {"type": "gate_asked", "reason": reason, "command": command[:300],
                                         "tool_use_id": data.get("tool_use_id")})
    except Exception:
        pass


if __name__ == "__main__":
    main()
