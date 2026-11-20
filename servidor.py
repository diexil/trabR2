import socket
import sys
import threading

TAM_FILA = 50
TAM_MAX = 1024*10

def atende_conexao(connfd, cliente_addr):

    print(f"[SERVIDOR] Cliente conectado: {cliente_addr}")

    try:
        while True:
            # Recebe dados do cliente, obs essa funcao eh bloqueante 
            buffer = connfd.recv(TAM_MAX)

            if not buffer:
                break

            print(f"[SERVIDOR] Mensagem recebida: {buffer}")

            # Envia a mesma mensagem 
            connfd.sendall(buffer)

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
    
    servidor.bind(('', porta))

    servidor.listen(TAM_FILA)

    print(f"[servidor] ouvindo na porta {porta}")

    while True:
        connfd, cliente_addr = servidor.accept()

        # cria uma thread nova para a conexao nova, tudo que chegar dela vai ser processado em atende_conexao
        threading.Thread(target=atende_conexao, args=(connfd, cliente_addr)).start()
        pass


if __name__ == '__main__':
    main()