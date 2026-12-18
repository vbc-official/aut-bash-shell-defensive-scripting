#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="226"
SKILL_SLUG="aut-bash-shell-defensive-scripting"
REPO_URL="https://github.com/vbc-official/aut-bash-shell-defensive-scripting.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Script Purpose & Target Environment" "Description of the automation task, target OS/distro (Ubuntu, Alpine, macOS), and minimum Bash version (4.x or 5.x)."
  printf '  - %s: %s\n' "CLI Arguments & Flags" "Required positional arguments, optional flags, default values, and `--dry-run` or `--verbose` behavior."
  printf '  - %s: %s\n' "External Dependencies" "Commands the script invokes (such as `curl`, `jq`, `rsync`, or `tar`) that must be verified at startup."
  printf '  - %s: %s\n' "Failure & Cleanup Policy" "Expected exit codes, temporary artifact paths, and rollback or notification actions on non-zero exit."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Executable Bash script with `#!/usr/bin/env bash` and `set -euo pipefail` enabled."
  printf '%s\n' "2. [ ] Pre-flight dependency check and structured `usage()` help output."
  printf '%s\n' "3. [ ] Guaranteed `mktemp` + `trap cleanup EXIT` resource teardown."
  printf '%s\n' "4. [ ] Zero warnings from `shellcheck` and verified execution on paths containing spaces."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
