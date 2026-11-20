import socket
import sys
import threading
import time
from datetime import datetime
import builtins

TAM_MAX = 1024 * 10


def print(*args, **kwargs):
    agora = datetime.now().strftime("%H:%M:%S")
    builtins.print(f"[{agora}]", *args, **kwargs)


def cliente(id_cliente, tempo, porta):

    try:
        cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        cliente.connect(("127.0.0.1", porta))

        cliente.sendall(f"{id_cliente} {tempo}".encode())

        resposta = cliente.recv(TAM_MAX)

        # se formos fazer o envio de mais de uma mensagem do mesmo cliente, vai ter que ter um loop aqui

        cliente.close()
        porta_servidor = resposta.decode()
        print(
            f"[CARGA] cliente {id_cliente} rodou por {tempo}s (atendido pelo servidor {porta_servidor})"
        )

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
