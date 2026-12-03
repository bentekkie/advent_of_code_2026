#!/usr/bin/env bash
set -euo pipefail

echo "Installing pre-commit..."
python3 -m pip install --user -q pre-commit
export PATH="$HOME/.local/bin:$PATH"

echo "Installing git hooks..."
pre-commit install

echo "Setup complete!"
