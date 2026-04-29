#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

check() {
  local label="$1"
  local path="$2"
  if [ -e "$path" ]; then
    echo "[OK] $label: $path"
  else
    echo "[FAIL] $label: $path" >&2
    exit 1
  fi
}

echo "Validating empirical workbench at: $ROOT"

check "root README" "$ROOT/README.md"
check "root AGENTS" "$ROOT/AGENTS.md"
check "workflow profile" "$ROOT/WORKFLOW_PROFILE.md"
check "stata config" "$ROOT/config/stata.yml"
check "runner" "$ROOT/stata_runner/run_stata.py"
check "project scaffold script" "$ROOT/scripts/new-empirical-project.sh"
check "validator" "$ROOT/scripts/validate-empirical-workbench.sh"
check "Stata do template" "$ROOT/docs/stata_do_template.do"
check "protocol doc" "$ROOT/docs/empirical_execution_protocol.md"
check "projects dir" "$ROOT/projects"
check "demo project" "$ROOT/projects/demo_paper"
check "demo do file" "$ROOT/projects/demo_paper/do/_smoke_test.do"

echo "[OK] Empirical workbench structure is present."
