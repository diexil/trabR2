from datetime import datetime
import socket
import sys
import time
import builtins

TAM_FILA = 50
TAM_MAX = 1024 * 10


def print(*args, **kwargs):
    agora = datetime.now().strftime("%H:%M:%S")
    builtins.print(f"[{agora}]", *args, **kwargs)


def atende_conexao(connfd, cliente_addr, porta):
    try:
        while True:
            buffer = connfd.recv(TAM_MAX)   # bloqueante

            if not buffer:
                print(f"[SERVIDOR {porta}] sonda do monitor")   # conexao sem dados
                break

            partes = buffer.decode().split()

            if len(partes) < 2 or not partes[1].isdigit():
                print(f"[SERVIDOR {porta}] mensagem invalida ignorada: {buffer!r}")
                break

            id_cliente = partes[0]
            tempo = int(partes[1])

            print(f"[SERVIDOR {porta}] recebi o cliente {id_cliente}, dormindo {tempo}s...")
            time.sleep(tempo)   # simula o processamento
            print(f"[SERVIDOR {porta}] terminei o cliente {id_cliente}")

            connfd.sendall(str(porta).encode())

    except Exception as e:
        print(f"[SERVIDOR {porta}] erro na conexao: {e}")
    finally:
        connfd.close()

def main():

    if len(sys.argv) != 2:
        print(f"Uso correto: {sys.argv[0]} <porta>")
        sys.exit(1)

    porta = int(sys.argv[1])

    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind(("", porta))
    servidor.listen(TAM_FILA)

    print(f"[SERVIDOR {porta}] ouvindo na porta {porta}")

    while True:
        connfd, cliente_addr = servidor.accept()
        atende_conexao(connfd, cliente_addr, porta)   # sem thread: processa em serie


if __name__ == "__main__":
    main()