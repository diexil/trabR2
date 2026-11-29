import socket
import sys
import threading
threading.stack_size(512 * 1024)
import time
from datetime import datetime
import builtins

TAM_MAX = 1024 * 10


def print(*args, **kwargs):
    agora = datetime.now().strftime("%H:%M:%S")
    builtins.print(f"[{agora}]", *args, **kwargs)


def cliente(id_cliente, tempo, porta):
    try:
        conexao = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        conexao.connect(("127.0.0.1", porta))
        conexao.sendall(f"{id_cliente} {tempo}".encode())
        resposta = conexao.recv(TAM_MAX)
        conexao.close()

        if not resposta:
            print(f"[CARGA] cliente {id_cliente} PERDEU o servidor (sem resposta)")
        elif resposta == b"NENHUM":
            print(f"[CARGA] cliente {id_cliente} REJEITADO (nenhum servidor disponivel)")
        else:
            print(f"[CARGA] cliente {id_cliente} rodou por {tempo}s (atendido pelo servidor {resposta.decode()})")
    except Exception as e:
        print(f"[CARGA] cliente {id_cliente} erro: {e}")


def main():

    if len(sys.argv) < 4:
        print(f"Uso: {sys.argv[0]} <porta_lb> <id1> <tempo1> <id2> <tempo2> ...")
        sys.exit(1)

    porta = int(sys.argv[1])
    args = sys.argv[2:]

    # esse trecho aqui vai pegar cada par passado de argumento (id, tempo) e criar uma thread
    threads = []
    for k in range(0, len(args), 2):
        id_cliente = args[k]
        tempo = int(args[k + 1])
        t = threading.Thread(target=cliente, args=(id_cliente, tempo, porta))
        t.start()
        threads.append(t)

    # percorre e aguarda todas as threads terminarem
    for t in threads:
        t.join()


if __name__ == "__main__":
    main()
