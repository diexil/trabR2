import socket
import sys
import threading

TAM_MAX = 1024*10
TAM_FILA = 50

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

def atende_cliente(conn_cliente, cliente_addr, porta_tabela, politica):

    print(f"[LB] cliente conectado: {cliente_addr}")

    # primeiro, pega a porta do servidor que vai atender esse cliente, consultando a tabela
    resposta = consulta_tabela(porta_tabela, f"ESCOLHER {politica}")

    if resposta == "NENHUM":
        print(f"[LB] nenhum servidor disponível para {cliente_addr}")
        conn_cliente.close()
        return
    else:
        ip, porta = resposta.split()
        porta = int(porta)
        print(f"[LB] cliente {cliente_addr} será atendido pelo servidor {ip}:{porta}")

    # conecta no servidor
    conn_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    conn_servidor.connect((ip, porta))

    # cria as duas threads, um que recebe e outra que envia para uma conexao
    t1 = threading.Thread(target=repassa, args=(conn_cliente, conn_servidor))  # cliente → servidor
    t2 = threading.Thread(target=repassa, args=(conn_servidor, conn_cliente))  # servidor → cliente
    
    # inicia as threads
    t1.start()
    t2.start()

    #espera as threads terminarem
    t1.join()
    t2.join()

    consulta_tabela(porta_tabela, f"DECREMENTAR {porta}")
    print(f"[LB] conexão com {cliente_addr} finalizada")

def consulta_tabela(porta_tabela, msg):

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)    
    s.connect(('127.0.0.1', porta_tabela))
    s.sendall(msg.encode())
    resposta = s.recv(TAM_MAX).decode()
    s.close()
    return resposta

def main():

    # uso: python3 lb.py <porta_lb> <politica> <porta_tabela>

    if len(sys.argv) != 4:
            print(f"Uso correto: {sys.argv[0]} <porta_lb> <politica> <porta_tabela>")
            sys.exit(1)

    porta = int(sys.argv[1])
    politica = sys.argv[2]
    porta_tabela = int(sys.argv[3])
    lb = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    lb.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    lb.bind(('', porta))

    print(f"[LB] ouvindo na porta {porta}")

    lb.listen(TAM_FILA)

    while True:

        connfd, cliente_addr = lb.accept()
        # cria uma thread nova para a conexao nova, tudo que chegar dela vai ser processado em atende_conexao
        threading.Thread(target=atende_cliente, args=(connfd, cliente_addr, porta_tabela, politica)).start()


if __name__ == '__main__':
    main()