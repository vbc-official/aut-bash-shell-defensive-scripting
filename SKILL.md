---
name: aut-bash-shell-defensive-scripting
description: >-
  Use when: Writing or refactoring deployment, CI/CD, or system maintenance Bash scripts that must fail fast on errors. Authors production-grade Bash scripts using strict error handling, safe variable quoting, temporary file cleanup traps, and ShellCheck compliance to prevent silent failures and word-splitting bugs. Produces: Executable Bash script with `#!/usr/bin/env bash` and `set -euo pipefail` enabled. | Kích hoạt khi cần: Viết script Bash phòng thủ với Strict Mode và trích dẫn biến an toàn - Viết Bash script chuẩn production với xử lý lỗi nghiêm ngặt, trích dẫn biến an toàn, bẫy dọn file tạm và tuân thủ ShellCheck để ngăn lỗi ngầm và lỗi tách từ..
---

# Defensive Bash Scripting with Strict Mode and Safe Quoting (Viết script Bash phòng thủ với Strict Mode và trích dẫn biến an toàn)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-bash-shell-defensive-scripting`
> **VI Summary:** Viết Bash script chuẩn production với xử lý lỗi nghiêm ngặt, trích dẫn biến an toàn, bẫy dọn file tạm và tuân thủ ShellCheck để ngăn lỗi ngầm và lỗi tách từ.

## 1. When to Use / Khi nào kích hoạt
- Writing or refactoring deployment, CI/CD, or system maintenance Bash scripts that must fail fast on errors.
- Eliminating silent failures caused by unset variables, broken pipelines, or unquoted paths containing spaces.
- Adding deterministic cleanup handlers for temporary files, lockfiles, and background child processes.
- Auditing legacy shell scripts with ShellCheck before promoting them to scheduled cron or production runners.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Always enable unofficial strict mode (`set -euo pipefail`) and set `IFS=$'\n\t'` at the top of non-sourced scripts.
- Quote every variable expansion (`"$var"`) and use `"$@"` to preserve argument boundaries across function calls.
- Register a `trap cleanup EXIT` handler immediately after creating temporary directories or lockfiles with `mktemp`.
- Prefer Bash built-ins and `[[ ... ]]` conditionals over fragile external subshells or unquoted `[ ... ]` tests.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Script Purpose & Target Environment** | Description of the automation task, target OS/distro (Ubuntu, Alpine, macOS), and minimum Bash version (4.x or 5.x). |
| **CLI Arguments & Flags** | Required positional arguments, optional flags, default values, and `--dry-run` or `--verbose` behavior. |
| **External Dependencies** | Commands the script invokes (such as `curl`, `jq`, `rsync`, or `tar`) that must be verified at startup. |
| **Failure & Cleanup Policy** | Expected exit codes, temporary artifact paths, and rollback or notification actions on non-zero exit. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
### Step 1: Initialize Strict Header and Usage Guard
  - Start the script with `#!/usr/bin/env bash`, `set -euo pipefail`, and `IFS=$'\n\t'`.
  - Implement a `usage()` function and parse CLI flags with a `while [[ $# -gt 0 ]]` loop or `getopts`, failing immediately on unknown flags.

### Step 2: Validate Dependencies and Required Inputs
  - Check required binaries up front using `command -v <tool> >/dev/null 2>&1` and emit actionable errors to stderr.
  - Use parameter expansion (`${VAR:?missing VAR}`) for mandatory environment variables and explicit defaults (`${VAR:-default}`) for optional ones.

### Step 3: Manage Temporary State with Traps
  - Allocate scratch files or directories exclusively via `mktemp` or `mktemp -d` rather than predictable `/tmp` names.
  - Define a `cleanup()` function wired to `trap cleanup EXIT` so temp artifacts are removed on normal exit, error, or `SIGINT`/`SIGTERM`.

### Step 4: Implement Safe Iteration and Pipeline Handling
  - Iterate over filenames using NUL-delimited streams (`find ... -print0 | while IFS= read -r -d '' file`) or Bash arrays instead of parsing `ls`.
  - Handle expected non-zero exits in pipelines explicitly (e.g., `grep` returning 1 on no match) with `|| true` or an `if ! cmd; then` block.

### Step 5: Lint and Test Edge Cases
  - Run `shellcheck -S warning` on the script and resolve every quoting, globbing, and subshell warning.
  - Test the script against filenames with spaces, quotes, empty inputs, and missing dependencies in a dry-run pass.

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Strict mode header: `set -euo pipefail` catches non-zero commands (`-e`), unset variables (`-u`), and mid-pipe failures (`pipefail`).
- Safe array expansion: `"${args[@]}"` preserves each element; never flatten arrays into a single string.
- Logging helper: route all diagnostics to stderr (`printf '[%s] %s\n' "$(date -Iseconds)" "$*" >&2`) so stdout remains clean for data output.
- Read-only constants: declare immutable configuration values with `readonly` at script initialization.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Using `cd dir` without `|| exit 1` or a subshell, causing subsequent `rm -rf` commands to run in the wrong directory.
- [!] Writing `for f in $(cat list.txt)` or `for f in $(ls)`, which breaks on whitespace and triggers unintended pathname globbing.
- [!] Expecting `local var=$(failing_cmd)` to trigger `set -e` - `local` masks the exit code; declare `local var` first, then assign `var=$(failing_cmd)`.

### Verification Checklist
- [ ] Executable Bash script with `#!/usr/bin/env bash` and `set -euo pipefail` enabled.
- [ ] Pre-flight dependency check and structured `usage()` help output.
- [ ] Guaranteed `mktemp` + `trap cleanup EXIT` resource teardown.
- [ ] Zero warnings from `shellcheck` and verified execution on paths containing spaces.
