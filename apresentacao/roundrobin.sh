#!/bin/bash
cd "$(dirname "$0")/../commands" || exit 1
./matarTudo.sh >/dev/null 2>&1
./iniciar.sh 3 RR
sleep 2
cd "$(dirname "$0")/../src" || exit 1
python3 cliente.py 8080 1 3 2 3 3 3 4 3 5 3 6 3
grep "será atendido" ../logs/log_lb.txt
./matarTudo.sh >/dev/null 2>&1