#!/bin/bash

# Derruba o processo que esta ouvindo na porta TCP informada.
# Uso: ./kill_server.sh <porta>

if [ $# -ne 1 ]; then
    echo "Uso: $0 <porta>"
    exit 1
fi

PORTA=$1

if ! [[ "$PORTA" =~ ^[0-9]+$ ]]; then
    echo "Porta invalida: $PORTA"
    exit 1
fi

if command -v fuser >/dev/null 2>&1; then
    fuser -k "$PORTA/tcp" >/dev/null 2>&1
    STATUS=$?
elif command -v lsof >/dev/null 2>&1; then
    PIDS=$(lsof -tiTCP:"$PORTA" -sTCP:LISTEN)
    if [ -n "$PIDS" ]; then
        kill $PIDS
    fi
    STATUS=$?
else
    PIDS=$(ps -ef 2>/dev/null |
        grep "servidor\.py[[:space:]]*$PORTA\([[:space:]]\|$\)" |
        awk '{print $2}')
    if [ -n "$PIDS" ]; then
        kill $PIDS
        STATUS=$?
    else
        echo "Erro: nenhum processo do servidor encontrado na porta $PORTA."
        exit 1
    fi
fi

if [ "$STATUS" -eq 0 ]; then
    echo "Servidor na porta $PORTA derrubado."
else
    echo "Nenhum processo encontrado na porta $PORTA."
    exit 1
fi
