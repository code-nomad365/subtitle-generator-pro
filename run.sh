#!/usr/bin/env bash
# Quick runner for subtitle-generator-pro

PYTHON="/Users/weicheng/.pyenv/versions/3.11.8/bin/python"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# forward all args to main.py
"$PYTHON" "$SCRIPT_DIR/main.py" "$@"