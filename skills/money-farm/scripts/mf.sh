#!/usr/bin/env bash
# Helper registri money-farm. sqlite3 CLI tidak ada di VPS ini → pakai mf.py (stdlib Python).
exec python3 "$(dirname "$0")/mf.py" "$@"
