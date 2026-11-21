#!/bin/bash

# Compatibilidade com o nome antigo do projeto.
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
"$SCRIPT_DIR/kill_server.sh" "$@"