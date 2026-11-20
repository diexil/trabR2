import socket
import sys
import time

TAM_MAX = 1024 * 10
INTERVALO = 3
TIMEOUT_SONDA = 1


def consulta_tabela(porta_tabela, msg):

    # funcao identica ao do load balancer

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect(("127.0.0.1", porta_tabela))
    s.sendall(msg.encode())
    resposta = s.recv(TAM_MAX).decode()
    s.close()
    return resposta


def sonda(porta):

    # essa funcao so visa se o dado servidor ta up ou down

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(
        TIMEOUT_SONDA
    )  # isso aqui vai fazer com que a conexao falhe se nao conseguir conectar em TIMEOUT_SONDA segundos
    resultado = s.connect_ex(("127.0.0.1", porta))
    s.close()
    return resultado == 0  # (0 = conectou = servidor UP)


def main():
    # uso: python3 monitor.py <porta_tabela> <porta1> <porta2> ...
    porta_tabela = int(sys.argv[1])
    portas = [int(p) for p in sys.argv[2:]]

    print(f"[MONITOR] sondando {portas}, avisando a tabela na {porta_tabela}")

    while True:
        for porta in portas:
            # isso aqui percorre todos os servidores a cada INTERVALO segundos, verificando se ta up ou down
            if sonda(porta):
                consulta_tabela(porta_tabela, f"STATUS {porta} UP")
            else:
                consulta_tabela(porta_tabela, f"STATUS {porta} DOWN")

        time.sleep(INTERVALO)


if __name__ == "__main__":
    main()
