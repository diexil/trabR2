#!/bin/bash
# uso: ./iniciar.sh <N_servidores> <politica>
# ex:  ./iniciar.sh 3 LC

SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$SCRIPT_DIR" || exit 1
ROOT_DIR=$(cd "$SCRIPT_DIR/.." && pwd)

N=$1               # quantos servidores
POLITICA=$2        # RR ou LC

if [ -z "$N" ] || [ -z "$POLITICA" ]; then
    echo "Uso: $0 <N_servidores> <RR|LC>"
    exit 1
fi

if ! [[ "$N" =~ ^[0-9]+$ ]] || [ "$N" -lt 1 ]; then
    echo "N deve ser um inteiro maior que zero."
    exit 1
fi

if [ "$POLITICA" != "RR" ] && [ "$POLITICA" != "LC" ]; then
    echo "Politica invalida: use RR ou LC."
    exit 1
fi
PORTA_BASE=9000
PORTA_TABELA=7000
PORTA_LB=8080

# 1. limpa instâncias antigas, pra evitar conflito de portas
pkill -f servidor.py 2>/dev/null
pkill -f tabela.py 2>/dev/null
pkill -f lb.py 2>/dev/null
pkill -f monitor.py 2>/dev/null
sleep 1

# 2. garante a pasta de logs e zera o arquivo de PIDs
mkdir -p "$ROOT_DIR/logs"
> "$ROOT_DIR/logs/pids.txt"

# 3. sobe N servidores, guardando as portas numa lista
echo "subindo os $N servidores..."
PORTAS=""
for k in $(seq 1 $N); do
    porta=$((PORTA_BASE + k))
    python3 -u "$ROOT_DIR/src/servidor.py" $porta > "$ROOT_DIR/logs/log_server_$porta.txt" 2>&1 &
    echo $! >> "$ROOT_DIR/logs/pids.txt"
    echo "      -> servidor na porta $porta (PID $!)"
    PORTAS="$PORTAS $porta"                                # acumula na lista
done
sleep 1

echo "subindo a tabela..."
python3 -u "$ROOT_DIR/src/tabela.py" $PORTA_TABELA $PORTAS > "$ROOT_DIR/logs/log_tabela.txt" 2>&1 &
echo $! >> "$ROOT_DIR/logs/pids.txt"

sleep 1

echo "subindo  o load balancer..."
# 5. sobe o LB
python3 -u "$ROOT_DIR/src/lb.py" $PORTA_LB $POLITICA $PORTA_TABELA > "$ROOT_DIR/logs/log_lb.txt" 2>&1 &
echo $! >> "$ROOT_DIR/logs/pids.txt"

sleep 1

echo "subindo o monitor..."
# 6. sobe o monitor (mesmas portas dos servidores)
python3 -u "$ROOT_DIR/src/monitor.py" $PORTA_TABELA $PORTAS > "$ROOT_DIR/logs/log_monitor.txt" 2>&1 &
echo $! >> "$ROOT_DIR/logs/pids.txt"

echo "Sistema no ar: $N servidores ($PORTAS), politica $POLITICA, LB na $PORTA_LB"