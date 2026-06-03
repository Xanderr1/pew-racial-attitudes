#!/usr/bin/env bash
# One-command setup for the Pew ATP Wave 126 project.
# Creates a virtual environment, installs dependencies, and registers a Jupyter kernel.
#
# Usage:  bash setup.sh
# (On Windows, run the equivalent commands in PowerShell — see README.)

set -euo pipefail

PYTHON="${PYTHON:-python3}"

echo ">> Creating virtual environment (.venv)"
"$PYTHON" -m venv .venv

# shellcheck disable=SC1091
source .venv/bin/activate

echo ">> Upgrading pip and installing requirements"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo ">> Registering Jupyter kernel 'pew-atp'"
python -m ipykernel install --user --name pew-atp --display-name "Python (.venv pew-atp)"

echo ""
echo "Setup complete."
echo "Next: download ATP Wave 126 from pewresearch.org and put the .sav in data/raw/"
echo "      (see data/README.md), then run the notebooks 01 -> 05."
