#!/bin/bash
cd "$(dirname "$0")/../commands" || exit 1
./matarTudo.sh >/dev/null 2>&1
./iniciar.sh 3 LC
sleep 2

for c in "1 15" "2 15" "3 15" "4 15" "5 15" "6 2"; do
    python3 ../src/cliente.py 8080 $c >/dev/null 2>&1 &
    sleep 1
done
sleep 2
grep "será atendido" ../logs/log_lb.txt
