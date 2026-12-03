#!/usr/bin/env bash
# install.sh - check requirements, then link (or copy) this folder into the Claude Code skills directory.
# Usage:  bash install.sh [--dir PATH] [--copy] [--force]
#   default target: ~/.claude/skills/stylized3d. Nothing is downloaded or installed.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$HOME/.claude/skills/stylized3d"; COPY=0; FORCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dir) TARGET="${2:?--dir needs a path}"; shift 2;;
    --copy) COPY=1; shift;;
    --force) FORCE=1; shift;;
    -h|--help) sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *) echo "unknown option: $1" >&2; exit 2;;
  esac
done
MISSING=0; ok() { printf '  [ok]   %s\n' "$1"; }; bad() { printf '  [miss] %s\n' "$1"; MISSING=1; }; opt() { printf '  [opt]  %s\n' "$1"; }
echo "stylized3d: checking requirements"
command -v ffmpeg >/dev/null && ok "ffmpeg" || bad "ffmpeg (analysis, QA, assembly)"
command -v ffprobe >/dev/null && ok "ffprobe" || bad "ffprobe"
PY=""; for p in python3.11 python3.12 python3.13 python3.10 python3.9 python3; do
  command -v $p >/dev/null && "$p" -c 'import sys, numpy; assert sys.version_info >= (3, 9)' 2>/dev/null && PY=$p && break
done
[ -n "$PY" ] && ok "$PY with numpy (run the scripts with: $PY -I scripts/<name>.py)" || bad "Python 3.9+ with numpy (python3 -m pip install numpy)"
grep -q '"renoise"' "$HOME/.claude.json" 2>/dev/null && ok "Renoise MCP server configured" || opt "Renoise MCP server: needed to generate clips (MAGI-2)"
[ "$MISSING" = 1 ] && { echo "install what is missing, then run this again"; exit 1; }
if [ -e "$TARGET" ] || [ -L "$TARGET" ]; then
  [ "$FORCE" = 1 ] || { echo "$TARGET exists (use --force to replace it)"; exit 1; }
  rm -rf "$TARGET"
fi
mkdir -p "$(dirname "$TARGET")"
if [ "$COPY" = 1 ]; then cp -R "$HERE" "$TARGET"; else ln -s "$HERE" "$TARGET"; fi
echo "installed: $TARGET -> $HERE"
