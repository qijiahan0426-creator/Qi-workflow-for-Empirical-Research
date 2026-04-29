#!/usr/bin/env bash
# Create a new empirical project under projects/<slug>.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SLUG=""

usage() {
  cat <<'EOF'
Usage: scripts/new-empirical-project.sh --slug <project_slug>

Creates projects/<project_slug>/ with isolated config, data, do, logs, output,
and docs directories for empirical work.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --slug)
      SLUG="${2:-}"; shift 2 ;;
    -h|--help)
      usage; exit 0 ;;
    *)
      echo "Unknown argument: $1" >&2
      usage
      exit 2 ;;
  esac
done

if [ -z "$SLUG" ]; then
  usage
  exit 2
fi

case "$SLUG" in
  *[!A-Za-z0-9._-]*)
    echo "ERROR: slug may only contain letters, numbers, dot, underscore, and hyphen: $SLUG" >&2
    exit 1 ;;
esac

PROJECT="$ROOT/projects/$SLUG"
if [ -e "$PROJECT" ]; then
  echo "ERROR: project already exists: $PROJECT" >&2
  exit 1
fi

mkdir -p \
  "$PROJECT/config" \
  "$PROJECT/data/raw" \
  "$PROJECT/data/work" \
  "$PROJECT/data/final" \
  "$PROJECT/do" \
  "$PROJECT/logs/stata" \
  "$PROJECT/output/tables" \
  "$PROJECT/output/figures" \
  "$PROJECT/output/data" \
  "$PROJECT/output/manifests" \
  "$PROJECT/docs"

cat > "$PROJECT/README.md" <<EOF
# $SLUG

Formal empirical project workspace.

## Standard Runner Command

\`\`\`bash
python /Users/qijiahan/Desktop/实证工作专家/stata_runner/run_stata.py --project $SLUG --do do/<script>.do
\`\`\`

## Directory Contract

- \`data/raw/\`: immutable source data
- \`data/work/\`: intermediate working data
- \`data/final/\`: final analysis datasets
- \`do/\`: runnable Stata scripts
- \`logs/stata/\`: runner logs
- \`output/{tables,figures,data,manifests}/\`: classified evidence-chain outputs
- \`docs/\`: project notes, scheme explanations, appendices

## Workflow Rules

- Keep every artifact inside this project folder.
- Put raw source files only in \`data/raw/\`.
- Put new Stata scripts only in \`do/\`.
- Put generated logs only in \`logs/stata/\`.
EOF

cp "$ROOT/docs/stata_do_template.do" "$PROJECT/do/_template_main.do"
cp "$ROOT/docs/project_agent_template.md" "$PROJECT/AGENT.md"

touch \
  "$PROJECT/config/.gitkeep" \
  "$PROJECT/data/raw/.gitkeep" \
  "$PROJECT/data/work/.gitkeep" \
  "$PROJECT/data/final/.gitkeep" \
  "$PROJECT/logs/stata/.gitkeep" \
  "$PROJECT/output/tables/.gitkeep" \
  "$PROJECT/output/figures/.gitkeep" \
  "$PROJECT/output/data/.gitkeep" \
  "$PROJECT/output/manifests/.gitkeep" \
  "$PROJECT/docs/.gitkeep"

echo "Created empirical project: $PROJECT"
echo "Template do-file: $PROJECT/do/_template_main.do"
echo "Project agent file: $PROJECT/AGENT.md"
