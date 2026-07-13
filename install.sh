#!/bin/zsh
set -euo pipefail

ROOT=${0:A:h}
SHARE="$HOME/.local/share/truepng-mcp"
VENV="$SHARE/venv"
BIN="$HOME/.local/bin"

mkdir -p "$SHARE" "$BIN" "$HOME/.cache/truepng-mcp"
rsync -a --delete --exclude .git --exclude .venv --exclude audit --exclude '*.pyc' "$ROOT/" "$SHARE/source/"
uv venv --clear --python 3.12 "$VENV"
uv pip install --python "$VENV/bin/python" "$SHARE/source"
if [[ "${TRUEPNG_INSTALL_AI:-0}" == "1" ]]; then
  uv pip install --python "$VENV/bin/python" "$SHARE/source[ai]"
fi
ln -sfn "$VENV/bin/truepng" "$BIN/truepng"
"$BIN/truepng" doctor
