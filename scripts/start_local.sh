#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -d ".venv" ]]; then
  python3 -m venv .venv
fi

source .venv/bin/activate
python -m pip install -r requirements.txt >/dev/null

if [[ -f ".env" ]]; then
  set -a
  source .env
  set +a
fi

echo "Project root: $ROOT"
echo "Python: $(python --version)"
python -m pytest -q -p no:cacheprovider
python scripts/run_agent_pipeline.py --project demo-product --stage to-prediction --mode local

if [[ -n "${LOVART_ACCESS_KEY:-}" && -n "${LOVART_SECRET_KEY:-}" ]]; then
  echo "Lovart credentials: configured"
  LOVART_SKILL_DIR="${LOVART_SKILL_DIR:-$HOME/.codex/skills/lovart-skill}"
  if [[ -f "$LOVART_SKILL_DIR/agent_skill.py" ]]; then
    python3 "$LOVART_SKILL_DIR/agent_skill.py" query-mode || true
  else
    echo "Lovart skill: not installed at $LOVART_SKILL_DIR"
  fi
else
  echo "Lovart credentials: missing LOVART_ACCESS_KEY / LOVART_SECRET_KEY"
  echo "Open https://www.lovart.ai/ and create API credentials, then put them in .env"
fi

if command -v higgsfield >/dev/null 2>&1; then
  echo "Higgsfield CLI: $(command -v higgsfield)"
elif [[ -n "${HIGGSFIELD_API_KEY:-}" ]]; then
  echo "Higgsfield API key: configured"
else
  echo "Higgsfield: API/CLI unavailable; use the current project's documented manual workflow"
fi
