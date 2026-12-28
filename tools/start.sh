#!/usr/bin/env bash
# Runs by itself when Claude Code opens this folder: where things stand (tools/next.py), or what a new computer still needs
cd "$(dirname "$0")/.." && . tools/env.sh
if python3 -c "" 2>/dev/null; then python3 tools/next.py; exit; fi
echo "STEVE COMMENTARY KIT. Guide: CLAUDE.md. A new computer, so the software comes first."; bash tools/setup.sh --check
echo "ASK THE PERSON: May I install what is missing? (bash tools/setup.sh). Then run: bash tools/start.sh"
