import socket
import sys
import threading

TAM_MAX = 1024*10
TAM_FILA = 50

# *********** mudar isso aqui depois quando tiver a tabela pronta
SERVIDOR_IP = '127.0.0.1'
SERVIDOR_PORTA = 9001

def repassa(origem, destino):

    # recebe a solicitacao do cliente e envia para o servidor, e vice-versa

    try:
        while True:
            dados = origem.recv(TAM_MAX)
            if dados == b'':
                break         
            destino.sendall(dados)          
    except: pass
    finally:
        origem.close(); destino.close()

def atende_cliente(conn_cliente, cliente_addr):

    print(f"[LB] cliente conectado: {cliente_addr}")

    # 1. conecta no servidor
    conn_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    conn_servidor.connect((SERVIDOR_IP, SERVIDOR_PORTA))

    # cria as duas threads, um que recebe e outra que envia para uma conexao
    t1 = threading.Thread(target=repassa, args=(conn_cliente, conn_servidor))  # cliente → servidor
    t2 = threading.Thread(target=repassa, args=(conn_servidor, conn_cliente))  # servidor → cliente
    
    # inicia as threads
    t1.start()
    t2.start()

    #espera as threads terminarem
    t1.join()
    t2.join()

    print(f"[LB] conexão com {cliente_addr} finalizada")

def main():

    if len(sys.argv) != 2:
            print(f"Uso correto: {sys.argv[0]} <porta>")
            sys.exit(1)

    porta = int(sys.argv[1])
    lb = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    lb.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    lb.bind(('', porta))

    print(f"[LB] ouvindo na porta {porta}")

    lb.listen(TAM_FILA)

    while True:

        connfd, cliente_addr = lb.accept()
        # cria uma thread nova para a conexao nova, tudo que chegar dela vai ser processado em atende_conexao
        threading.Thread(target=atende_cliente, args=(connfd, cliente_addr)).start()


if __name__ == '__main__':
    main()