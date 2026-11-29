#!/bin/bash

# esse script simula a recuperacao de um servidor, e mostra como o LB detecta a recuperacao e volta a redirecionar os clientes para o servidor que voltou.

cd "$(dirname "$0")/../commands" || exit 1
titulo() { echo -e "\033[1;34m> $1\033[0m"; }

./matarTudo.sh >/dev/null 2>&1
./iniciar.sh 3 LC
sleep 2

titulo "Matando servidor 9001"
./kill_server.sh 9001
sleep 5

titulo "9001 detectado como DOWN:"
grep -F "servidor 9001: UP -> DOWN" ../logs/log_tabela.txt

titulo "Requisicoes com o 9001 fora (so 9002 e 9003):"
python3 ../src/cliente.py 8080 1 2 2 2 3 2 4 2

titulo "Reiniciando servidor 9001"
./reiniciarServidor.sh 9001
sleep 5

titulo "9001 detectado como UP de novo:"
grep -F "servidor 9001: DOWN -> UP" ../logs/log_tabela.txt

titulo "Requisicoes apos a recuperacao (9001 volta a atender):"
python3 ../src/cliente.py 8080 5 2 6 2 7 2 8 2 9 2 10 2
