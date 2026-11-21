#!/bin/bash

set -euo pipefail

# Teste automatizado de falha e recuperacao.
# Uso: ./test_failover.sh <N_servidores> <RR|LC>

if [ $# -ne 2 ]; then
    echo "Uso: $0 <N_servidores> <RR|LC>"
    exit 1
fi

N=$1
POLITICA=$2
PORTA_BASE=9000
PORTA_LB=8080
PORTA_DERRUBADA=$((PORTA_BASE + 1))

if [ "$POLITICA" != "RR" ] && [ "$POLITICA" != "LC" ]; then
    echo "Politica invalida: use RR ou LC."
    exit 1
fi

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$SCRIPT_DIR" || exit 1
ROOT_DIR=$(cd "$SCRIPT_DIR/.." && pwd)

trap './matarTudo.sh >/dev/null 2>&1 || true' EXIT

./iniciar.sh "$N" "$POLITICA"

echo "Iniciando carga longa..."
python3 -u "$ROOT_DIR/src/cliente.py" "$PORTA_LB" 1 12 2 12 3 12 4 12 5 12 6 12 &
CARGA_PID=$!

sleep 3
echo "Derrubando servidor $PORTA_DERRUBADA..."
./kill_server.sh "$PORTA_DERRUBADA"

sleep 5
echo "--- estado apos a queda ---"
grep -F "servidor $PORTA_DERRUBADA: DOWN" "$ROOT_DIR/logs/log_monitor.txt" \
    && grep -F "servidor $PORTA_DERRUBADA: UP -> DOWN" "$ROOT_DIR/logs/log_tabela.txt"

echo "Aguardando carga atual terminar..."
wait "$CARGA_PID"

echo "Iniciando carga apos a queda..."
python3 -u "$ROOT_DIR/src/cliente.py" "$PORTA_LB" 7 3 8 3 9 3

echo "Reiniciando servidor $PORTA_DERRUBADA..."
./reiniciarServidor.sh "$PORTA_DERRUBADA"

sleep 5
echo "--- estado apos a recuperacao ---"
grep -F "servidor $PORTA_DERRUBADA: UP" "$ROOT_DIR/logs/log_monitor.txt" \
    && grep -F "servidor $PORTA_DERRUBADA: DOWN -> UP" "$ROOT_DIR/logs/log_tabela.txt"

echo "Enviando carga apos a recuperacao..."
python3 -u "$ROOT_DIR/src/cliente.py" "$PORTA_LB" 10 3 11 3 12 3

echo "Teste concluido para N=$N, politica=$POLITICA."
