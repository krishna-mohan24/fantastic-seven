#!/usr/bin/env python3
"""Check a branch name and a PR title against the FantasticSeven git conventions.

Usage: check_names.py --branch <name> [--title <pr title>]
"""
import re
import sys

TYPES = {"feat": "✨", "fix": "🐛", "test": "✅", "infra": "🏗️", "ci": "👷", "docs": "📝", "refactor": "♻️", "chore": "🔧"}
BRANCH = re.compile(rf"^({'|'.join(TYPES)})/[a-z0-9]+(-[a-z0-9]+)*$")
TITLE = re.compile(r"^(\S+) (\w+)\(([a-z0-9-]+)\): (\S.*)$")
EXEMPT = {"main"}


def branch_errors(name: str) -> list[str]:
    if name in EXEMPT or name.startswith(("dependabot/", "renovate/")):
        return []
    errors = []
    if not BRANCH.match(name):
        errors.append(f"branch '{name}' must look like <type>/<scope>-<description>, lowercase with hyphens, "
                      f"type one of {', '.join(TYPES)}")
    if len(name) > 50:
        errors.append(f"branch '{name}' is {len(name)} characters; the limit is 50")
    return errors


def title_errors(title: str) -> list[str]:
    m = TITLE.match(title)
    if not m:
        return [f"title '{title}' must look like '<emoji> <type>(<scope>): <summary>'"]
    emoji, kind, _, summary = m.groups()
    if kind not in TYPES:
        return [f"type '{kind}' must be one of {', '.join(TYPES)}"]
    errors = []
    if emoji.replace("️", "") != TYPES[kind].replace("️", ""):
        errors.append(f"type '{kind}' takes the emoji {TYPES[kind]}, not {emoji}")
    if summary.endswith("."):
        errors.append("the summary has no trailing period")
    return errors


def main(argv: list[str]) -> int:
    args = dict(zip(argv[::2], argv[1::2]))
    errors = branch_errors(args.get("--branch", "")) if "--branch" in args else []
    errors += title_errors(args["--title"]) if args.get("--title") else []
    for e in errors:
        print(f"::error::{e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
