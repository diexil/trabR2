#!/bin/bash
# uso: ./cliente.sh
# dispara o cliente contra o load balancer, em modo automatico (aleatorio) ou manual

PORTA_LB=8080

echo "Escolha o modo:"
echo "  1) automatico (ids sequenciais, tempos aleatorios)"
echo "  2) manual (voce digita os pares <id tempo>)"
read -p "opcao: " MODO

if [ "$MODO" = "1" ]; then
    read -p "quantos clientes? " N
    ARGS=""
    echo "gerando $N clientes:"
    for k in $(seq 1 $N); do
        tempo=$(( (RANDOM % 30) + 1 ))          # tempo aleatorio entre 1 e 30s
        ARGS="$ARGS $k $tempo"                   # id = k (sequencial)
        echo "   -> cliente id=$k, tempo=${tempo}s"
    done
    echo "disparando: python3 ../src/client.py $PORTA_LB$ARGS"
    python3 ../src/cliente.py $PORTA_LB $ARGS

elif [ "$MODO" = "2" ]; then
    read -p "digite os pares <id tempo> (ex: 1 5 2 6): " ARGS
    python3 ../src/cliente.py $PORTA_LB $ARGS

else
    echo "opcao invalida"
    exit 1
fi