#!/bin/bash
cd "$(dirname "$0")/../commands" || exit 1
titulo() { echo -e "\033[1;34m> $1\033[0m"; }

# esse script simula a queda de um servidor, e mostra como o LB detecta a queda e redireciona os clientes para os servidores restantes.

./matarTudo.sh >/dev/null 2>&1
./iniciar.sh 3 LC
sleep 2

titulo "Carga inicial (6 clientes)"
python3 ../src/cliente.py 8080 1 12 2 12 3 12 4 12 5 12 6 12 > ../logs/carga1.txt 2>&1 &
CARGA=$!
sleep 3

titulo "Matando servidor 9001"
./kill_server.sh 9001
sleep 5

titulo "9001 detectado como DOWN:"
grep -F "servidor 9001: UP -> DOWN" ../logs/log_tabela.txt

titulo "Clientes que tinham sido atribuidos ao 9001:"
grep "9001" ../logs/log_lb.txt | grep "atendido"

titulo "Carga: os clientes do 9001 voltam SEM servidor (conexao quebrou):"
wait "$CARGA"
cat ../logs/carga1.txt

titulo "Novas requisicoes apos a queda (so vao para 9002 e 9003):"
python3 ../src/cliente.py 8080 7 2 8 2 9 2 10 2 11 2 12 2 > ../logs/carga2.txt 2>&1
cat ../logs/carga2.txt

./matarTudo.sh >/dev/null 2>&1