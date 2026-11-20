#!/bin/bash
# mata tudo usando os PIDs guardados

kill $(cat logs/pids.txt) 2>/dev/null
> logs/pids.txt
echo "Sistema encerrado"