#!/usr/bin/env python3
"""Turn Claude Code's OpenTelemetry export on or off, and run the local Grafana stack.

Usage: observability.py up | down | enable | disable | status [--settings PATH]

enable/disable edit the "env" block of the user's Claude Code settings (~/.claude/settings.json by default).
Claude Code ignores these variables in a project's .claude/settings.json, so user settings are the only place a
plugin-guided setup can put them. A backup is written before any change.
"""
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

COMPOSE = Path(__file__).resolve().parents[1] / "observability" / "docker-compose.yml"
GRAFANA = "http://localhost:3000/d/fantastic-seven-claude-code"
# Prompt and tool content stay redacted: OTEL_LOG_USER_PROMPTS / OTEL_LOG_TOOL_DETAILS are deliberately not set.
ENV = {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "CLAUDE_CODE_ENHANCED_TELEMETRY_BETA": "1",  # traces are a beta feature
    "OTEL_METRICS_EXPORTER": "otlp",
    "OTEL_LOGS_EXPORTER": "otlp",
    "OTEL_TRACES_EXPORTER": "otlp",
    "OTEL_EXPORTER_OTLP_PROTOCOL": "grpc",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "http://localhost:4317",
    "OTEL_EXPORTER_OTLP_METRICS_TEMPORALITY_PREFERENCE": "cumulative",  # Prometheus needs cumulative counters
    "OTEL_METRIC_EXPORT_INTERVAL": "10000",
}


def read_settings(path: Path) -> dict:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))  # a broken file raises: never overwrite what we can't parse
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a JSON object")
    return data


def write_settings(path: Path, data: dict) -> None:
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + ".bak-fantastic-seven"))
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp-fantastic-seven")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def enable(path: Path) -> str:
    data = read_settings(path)
    env = data.setdefault("env", {})
    conflicts = {k: env[k] for k in ENV if k in env and env[k] != ENV[k]}
    if conflicts:
        return "Not changed: these are already set to other values: " + json.dumps(conflicts) + \
               ". Remove them first if you want FantasticSeven's local setup."
    env.update(ENV)
    write_settings(path, data)
    return f"Enabled in {path}. Restart Claude Code for it to take effect."


def disable(path: Path) -> str:
    data = read_settings(path)
    env = data.get("env") or {}
    removed = [k for k in ENV if env.get(k) == ENV[k]]  # only remove values this script set
    for k in removed:
        del env[k]
    if not env:
        data.pop("env", None)
    if removed:
        write_settings(path, data)
    return f"Removed {len(removed)} settings from {path}. Restart Claude Code for it to take effect."


def stack_up() -> bool:
    try:
        with urllib.request.urlopen("http://localhost:3000/api/health", timeout=2) as r:
            return r.status == 200
    except OSError:
        return False


def status(path: Path) -> str:
    env = (read_settings(path).get("env") or {})
    on = sum(env.get(k) == v for k, v in ENV.items())
    export = "on" if on == len(ENV) else "off" if on == 0 else f"partly set ({on}/{len(ENV)})"
    return f"Export in {path}: {export}\nLocal stack: {'running, ' + GRAFANA if stack_up() else 'not running'}"


def compose(*args: str) -> int:
    return subprocess.run(["docker", "compose", "-f", str(COMPOSE), *args]).returncode


def main(argv: list[str]) -> int:
    settings = Path.home() / ".claude" / "settings.json"
    if "--settings" in argv:
        i = argv.index("--settings")
        settings = Path(argv[i + 1]).expanduser()
        argv = argv[:i] + argv[i + 2:]
    cmd = argv[0] if argv else "status"
    if cmd == "up":
        code = compose("up", "-d")
        print(f"Grafana: {GRAFANA}" if code == 0 else "docker compose failed; is Docker running?")
        return code
    if cmd == "down":
        return compose("down")
    if cmd in ("enable", "disable", "status"):
        try:
            print({"enable": enable, "disable": disable, "status": status}[cmd](settings))
        except ValueError as e:
            print(f"Could not read {settings}: {e}. Nothing was changed.", file=sys.stderr)
            return 1
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
