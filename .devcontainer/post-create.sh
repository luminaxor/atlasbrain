#!/usr/bin/env bash
set -euo pipefail

# Install uv
if ! command -v uv >/dev/null 2>&1; then
  echo "[1/3] Installing uv..."
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi

export PATH="$HOME/.local/bin:$PATH"

# Configure nbstripout globally for Git
echo "[2/3] Setting up nbstripout..."
uv tool install nbstripout
nbstripout --install --global

# Sync project dependencies
if [ -f "pyproject.toml" ]; then
  echo "[3/3] Syncing dependencies with uv..."
  uv sync
else
  echo "[3/3] No pyproject.toml found; skipping uv sync."
fi

echo "Setup complete."
