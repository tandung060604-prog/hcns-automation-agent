#!/usr/bin/env bash
# Build blank templates (dataset layout) + PDF for workspace download picker.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${REPO_ROOT}/.venv/bin/python"
API="${HCNS_TEMPLATE_BUILD_API:-http://127.0.0.1:8765}"

if [ ! -x "$PYTHON" ]; then
  echo "venv missing at $PYTHON" >&2
  exit 1
fi

if ! curl -sf "$API/health" >/dev/null 2>&1; then
  echo "Start API on $API first (needed to map fields → placeholders)." >&2
  exit 1
fi

exec "$PYTHON" "$REPO_ROOT/scripts/build_dataset_blank_templates.py"
