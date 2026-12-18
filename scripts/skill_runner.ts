import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
