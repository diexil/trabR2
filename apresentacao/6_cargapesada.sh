#!/bin/bash
cd "$(dirname "$0")/../commands" || exit 1
titulo() { echo -e "\033[1;36m> $1\033[0m"; }

./matarTudo.sh >/dev/null 2>&1
./iniciar.sh 3 LC
sleep 2

titulo "Disparando 12 clientes ao mesmo tempo"
python3 ../src/cliente.py 8080 1 2 2 2 3 2 4 2 5 2 6 2 7 2 8 2 9 2 10 2 11 2 12 2

titulo "Quantos clientes cada servidor atendeu (esperado: ~4 cada):"
for p in 9001 9002 9003; do
    echo "servidor $p: $(grep -c "recebi o cliente" ../logs/log_server_$p.txt) clientes"
done

./matarTudo.sh >/dev/null 2>&1