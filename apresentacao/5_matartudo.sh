#!/bin/bash
cd "$(dirname "$0")/../commands" || exit 1
titulo() { echo -e "\033[1;36m> $1\033[0m"; }

./matarTudo.sh >/dev/null 2>&1
./iniciar.sh 3 LC
sleep 2

titulo "Matando todos os servidores"
./kill_server.sh 9001
./kill_server.sh 9002
./kill_server.sh 9003
sleep 5

titulo "Todos detectados como DOWN:"
grep -F "UP -> DOWN" ../logs/log_tabela.txt

titulo "Requisicoes com todos fora (devem ser rejeitadas):"
python3 ../src/cliente.py 8080 1 2 2 2 3 2

titulo "O LB respondeu NENHUM:"
grep -F "nenhum servidor" ../logs/log_lb.txt

titulo "Reiniciando apenas o 9002"
./reiniciarServidor.sh 9002
sleep 5

titulo "9002 detectado como UP:"
grep -F "servidor 9002: DOWN -> UP" ../logs/log_tabela.txt

titulo "Requisicoes apos religar (todas no 9002):"
python3 ../src/cliente.py 8080 4 2 5 2 6 2

./matarTudo.sh >/dev/null 2>&1