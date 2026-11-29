#!/bin/bash
# mata tudo usando os PIDs guardados

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$SCRIPT_DIR" || exit 1
ROOT_DIR=$(cd "$SCRIPT_DIR/.." && pwd)

kill $(cat "$ROOT_DIR/logs/pids.txt" 2>/dev/null) 2>/dev/null
> "$ROOT_DIR/logs/pids.txt"
echo "Sistema encerrado"