#!/usr/bin/env bash
# macOS / Linux : équivalent de 1_EXECUTER_TOUT.bat
set -e
cd "$(dirname "$0")"
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install -q --disable-pip-version-check -r requirements.txt
.venv/bin/python executer_tout.py "$@"
