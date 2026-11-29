import socket
import sys
import threading

threading.stack_size(512 * 1024)
TAM_MAX = 1024 * 10
TAM_FILA = 50


def repassa(origem, destino):

    try:
        while True:
            dados = origem.recv(TAM_MAX)
            if dados == b"":
                break
            destino.sendall(dados)
    except:
        pass
    finally:
        for s in (origem, destino):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except:
                pass
            try:
                s.close()
            except:
                pass


def atende_cliente(conn_cliente, cliente_addr, porta_tabela, politica):

    print(f"[LB] cliente conectado: {cliente_addr}\n")

    # primeiro, pega a porta do servidor que vai atender esse cliente, consultando a tabela
    resposta = consulta_tabela(porta_tabela, f"ESCOLHER {politica}")

    if resposta == "NENHUM":
        print(f"[LB] nenhum servidor disponível para {cliente_addr}")
        try:
            conn_cliente.recv(TAM_MAX)
            conn_cliente.sendall(b"NENHUM")
        except Exception:
            pass
        conn_cliente.close()
        return
    else:
        ip, porta = resposta.split()
        porta = int(porta)
        print(f"[LB] cliente {cliente_addr} será atendido pelo servidor {ip}:{porta}\n")

    # conecta no servidor
    conn_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        conn_servidor.connect((ip, porta))
        t1 = threading.Thread(target=repassa, args=(conn_cliente, conn_servidor))
        t2 = threading.Thread(target=repassa, args=(conn_servidor, conn_cliente))
        t1.start(); t2.start()
        t1.join(); t2.join()
    except Exception as e:
        print(f"[LB] falha ao atender {cliente_addr} no servidor {porta}: {e}\n")
        conn_cliente.close()
        conn_servidor.close()
    finally:
        consulta_tabela(porta_tabela, f"DECREMENTAR {porta}")
        print(f"[LB] conexão com {cliente_addr} finalizada\n")


def consulta_tabela(porta_tabela, msg):

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect(("127.0.0.1", porta_tabela))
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

    lb.bind(("", porta))

    print(f"[LB] ouvindo na porta {porta}\n")

    lb.listen(TAM_FILA)

    while True:

        connfd, cliente_addr = lb.accept()
        # cria uma thread nova para a conexao nova, tudo que chegar dela vai ser processado em atende_conexao
        threading.Thread(
            target=atende_cliente, args=(connfd, cliente_addr, porta_tabela, politica)
        ).start()


if __name__ == "__main__":
    main()
