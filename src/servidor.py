from asyncio import sleep
from datetime import datetime
import socket
import sys
import threading
import time
import builtins

TAM_FILA = 50
TAM_MAX = 1024 * 10


def print(*args, **kwargs):
    agora = datetime.now().strftime("%H:%M:%S")
    builtins.print(f"[{agora}]", *args, **kwargs)


def atende_conexao(connfd, cliente_addr, porta):

    print(f"[SERVIDOR] Cliente conectado: {cliente_addr}")

    try:
        while True:
            # Recebe dados do cliente, obs essa funcao eh bloqueante
            buffer = connfd.recv(TAM_MAX)

            if not buffer:
                break

            tempo = int(buffer.decode().split()[1])
            cliente = buffer.decode().split()[0]

            print(
                f"[SERVIDOR] Mensagem recebida de {cliente} para dormir {tempo} segundos."
            )

            tempo = int(buffer.decode().split()[1])  # extrai o tempo da mensagem
            print(f"[SERVIDOR] dormindo por {tempo} segundos...")
            time.sleep(tempo)  # simula o processamento da mensagem
            id_cliente = buffer.decode().split()[0]  # extrai o id do cliente

            print(f"[SERVIDOR] terminei de processar o cliente {id_cliente}")

            connfd.sendall(str(porta).encode())
    finally:
        connfd.close()
        print(f"[SERVIDOR] Conexão com {cliente_addr} encerrada.")


def main():

    if len(sys.argv) != 2:
        print(f"Uso correto: {sys.argv[0]} <porta>")
        sys.exit(1)

    porta = int(sys.argv[1])

    # Cria socket TCP (IPv4 + TCP)
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    servidor.bind(("", porta))

    servidor.listen(TAM_FILA)

    print(f"[servidor] ouvindo na porta {porta}")

    while True:
        connfd, cliente_addr = servidor.accept()

        # cria uma thread nova para a conexao nova, tudo que chegar dela vai ser processado em atende_conexao
        threading.Thread(
            target=atende_conexao, args=(connfd, cliente_addr, porta)
        ).start()
        pass


if __name__ == "__main__":
    main()
