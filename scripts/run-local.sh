#!/usr/bin/env bash
set -euo pipefail

# Local development startup script for python-repo-evaluator API

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
VENV_PATH="${PROJECT_ROOT}/.venv"

if [ ! -d "$VENV_PATH" ]; then
    echo "Virtual environment not found at $VENV_PATH"
    echo "Run: python -m venv .venv && source .venv/bin/activate && pip install -e \".[dev]\""
    exit 1
fi

source "$VENV_PATH/bin/activate"

HOST="${REPO_EVALUATOR_HOST:-0.0.0.0}"
PORT="${REPO_EVALUATOR_PORT:-8000}"
LOG_LEVEL="${REPO_EVALUATOR_LOG_LEVEL:-info}"

echo "Starting python-repo-evaluator API on http://${HOST}:${PORT}"
echo "Health check: http://${HOST}:${PORT}/api/v1/health"
echo "Evaluate endpoint: POST http://${HOST}:${PORT}/api/v1/evaluate"
echo "Press Ctrl+C to stop"

exec uvicorn repo_evaluator.main:app \
    --host "$HOST" \
    --port "$PORT" \
    --log-level "$LOG_LEVEL" \
    --reload
