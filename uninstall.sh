#!/bin/zsh
set -euo pipefail
rm -f "$HOME/.local/bin/truepng"
rm -rf "$HOME/.local/share/truepng-mcp"
printf 'Model cache retained at %s\n' "$HOME/.cache/truepng-mcp"
