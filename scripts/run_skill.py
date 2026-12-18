#!/usr/bin/env python3
"""Python runner and input validator for aut-bash-shell-defensive-scripting."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "226",
  "slug": "aut-bash-shell-defensive-scripting",
  "title": "Defensive Bash Scripting with Strict Mode and Safe Quoting",
  "description": "Authors production-grade Bash scripts using strict error handling, safe variable quoting, temporary file cleanup traps, and ShellCheck compliance to prevent silent failures and word-splitting bugs.",
  "category": "Workflow Automation & Scripting",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Script Purpose & Target Environment",
      "detail": "Description of the automation task, target OS/distro (Ubuntu, Alpine, macOS), and minimum Bash version (4.x or 5.x)."
    },
    {
      "field": "CLI Arguments & Flags",
      "detail": "Required positional arguments, optional flags, default values, and `--dry-run` or `--verbose` behavior."
    },
    {
      "field": "External Dependencies",
      "detail": "Commands the script invokes (such as `curl`, `jq`, `rsync`, or `tar`) that must be verified at startup."
    },
    {
      "field": "Failure & Cleanup Policy",
      "detail": "Expected exit codes, temporary artifact paths, and rollback or notification actions on non-zero exit."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Initialize Strict Header and Usage Guard",
      "actions": [
        "Start the script with `#!/usr/bin/env bash`, `set -euo pipefail`, and `IFS=$'\\n\\t'`.",
        "Implement a `usage()` function and parse CLI flags with a `while [[ $# -gt 0 ]]` loop or `getopts`, failing immediately on unknown flags."
      ]
    },
    {
      "stepTitle": "Validate Dependencies and Required Inputs",
      "actions": [
        "Check required binaries up front using `command -v <tool> >/dev/null 2>&1` and emit actionable errors to stderr.",
        "Use parameter expansion (`${VAR:?missing VAR}`) for mandatory environment variables and explicit defaults (`${VAR:-default}`) for optional ones."
      ]
    },
    {
      "stepTitle": "Manage Temporary State with Traps",
      "actions": [
        "Allocate scratch files or directories exclusively via `mktemp` or `mktemp -d` rather than predictable `/tmp` names.",
        "Define a `cleanup()` function wired to `trap cleanup EXIT` so temp artifacts are removed on normal exit, error, or `SIGINT`/`SIGTERM`."
      ]
    },
    {
      "stepTitle": "Implement Safe Iteration and Pipeline Handling",
      "actions": [
        "Iterate over filenames using NUL-delimited streams (`find ... -print0 | while IFS= read -r -d '' file`) or Bash arrays instead of parsing `ls`.",
        "Handle expected non-zero exits in pipelines explicitly (e.g., `grep` returning 1 on no match) with `|| true` or an `if ! cmd; then` block."
      ]
    },
    {
      "stepTitle": "Lint and Test Edge Cases",
      "actions": [
        "Run `shellcheck -S warning` on the script and resolve every quoting, globbing, and subshell warning.",
        "Test the script against filenames with spaces, quotes, empty inputs, and missing dependencies in a dry-run pass."
      ]
    }
  ],
  "rules": [
    "Strict mode header: `set -euo pipefail` catches non-zero commands (`-e`), unset variables (`-u`), and mid-pipe failures (`pipefail`).",
    "Safe array expansion: `\"${args[@]}\"` preserves each element; never flatten arrays into a single string.",
    "Logging helper: route all diagnostics to stderr (`printf '[%s] %s\\n' \"$(date -Iseconds)\" \"$*\" >&2`) so stdout remains clean for data output.",
    "Read-only constants: declare immutable configuration values with `readonly` at script initialization."
  ],
  "pitfalls": [
    "Using `cd dir` without `|| exit 1` or a subshell, causing subsequent `rm -rf` commands to run in the wrong directory.",
    "Writing `for f in $(cat list.txt)` or `for f in $(ls)`, which breaks on whitespace and triggers unintended pathname globbing.",
    "Expecting `local var=$(failing_cmd)` to trigger `set -e` - `local` masks the exit code; declare `local var` first, then assign `var=$(failing_cmd)`."
  ],
  "checklist": [
    "Executable Bash script with `#!/usr/bin/env bash` and `set -euo pipefail` enabled.",
    "Pre-flight dependency check and structured `usage()` help output.",
    "Guaranteed `mktemp` + `trap cleanup EXIT` resource teardown.",
    "Zero warnings from `shellcheck` and verified execution on paths containing spaces."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
