#!/bin/bash

# Sobe novamente um servidor que foi derrubado.
# Uso: ./reiniciarServidor.sh <porta>

if [ $# -ne 1 ]; then
    echo "Uso: $0 <porta>"
    exit 1
fi

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$SCRIPT_DIR" || exit 1
ROOT_DIR=$(cd "$SCRIPT_DIR/.." && pwd)

PORTA=$1

if ! [[ "$PORTA" =~ ^[0-9]+$ ]]; then
    echo "Porta invalida: $PORTA"
    exit 1
fi

mkdir -p "$ROOT_DIR/logs"
python3 -u "$ROOT_DIR/src/servidor.py" "$PORTA" > "$ROOT_DIR/logs/log_server_$PORTA.txt" 2>&1 &
PID=$!
echo "$PID" >> "$ROOT_DIR/logs/pids.txt"
sleep 1

if kill -0 "$PID" 2>/dev/null; then
    echo "Servidor na porta $PORTA reiniciado (PID $PID)."
else
    echo "Falha ao reiniciar o servidor na porta $PORTA."
    exit 1
fi
