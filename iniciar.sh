#!/bin/bash
# uso: ./iniciar.sh <N_servidores> <politica>
# ex:  ./iniciar.sh 3 LC

N=$1               # quantos servidores
POLITICA=$2        # RR ou LC
PORTA_BASE=9000
PORTA_TABELA=7000
PORTA_LB=8080

# 1. limpa instâncias antigas, pra evitar conflito de portas
pkill -f servidor.py 2>/dev/null
pkill -f tabela.py 2>/dev/null
pkill -f lb.py 2>/dev/null
pkill -f monitor.py 2>/dev/null
sleep 1

# 2. zera o arquivo de PIDs
> logs/pids.txt

# 3. sobe N servidores, guardando as portas numa lista
echo "subindo os $N servidores..."
PORTAS=""
for k in $(seq 1 $N); do
    porta=$((PORTA_BASE + k))                    
    python3 -u servidor.py $porta > logs/log_server_$porta.txt 2>&1 &
    echo $! >> logs/pids.txt
    echo "      -> servidor na porta $porta (PID $!)"
    PORTAS="$PORTAS $porta"                                # acumula na lista
done
sleep 1

echo "subindo a tabela..."
python3 -u tabela.py $PORTA_TABELA $PORTAS > logs/log_tabela.txt 2>&1 &
echo $! >> logs/pids.txt

sleep 1

echo "subindo  o load balancer..."
# 5. sobe o LB
python3 -u lb.py $PORTA_LB $POLITICA $PORTA_TABELA > logs/log_lb.txt 2>&1 &
echo $! >> logs/pids.txt

sleep 1

echo "subindo o monitor..."
# 6. sobe o monitor (mesmas portas dos servidores)
python3 -u monitor.py $PORTA_TABELA $PORTAS > logs/log_monitor.txt 2>&1 &
echo $! >> logs/pids.txt

echo "Sistema no ar: $N servidores ($PORTAS), politica $POLITICA, LB na $PORTA_LB"