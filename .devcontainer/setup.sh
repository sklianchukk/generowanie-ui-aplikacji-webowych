#!/usr/bin/env bash
set -euo pipefail

VENV_DIR=".venv"

python -m venv "${VENV_DIR}"

"${VENV_DIR}/bin/pip" install --upgrade pip --quiet

echo "Installing runtime dependencies..."
"${VENV_DIR}/bin/pip" install -r requirements.txt

echo "Installing dev dependencies..."
"${VENV_DIR}/bin/pip" install -r requirements-dev.txt

echo ""
echo "Setup complete."
echo "Activate venv: source .venv/bin/activate"
echo "Run app: streamlit run app.py"
