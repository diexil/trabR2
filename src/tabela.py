import socket
import sys

TAM_MAX = 1024 * 10
TAM_FILA = 50

servidores = {}
rr_indice = 0


def escolher(politica):
    # escolhe um servidor UP pela política, incrementa sua contagem, retorna a porta (ou None).
    global rr_indice

    # lista das portas que estao up
    listaPortasUP = [
        porta for porta, info in servidores.items() if info["status"] == "UP"
    ]

    if not listaPortasUP:
        return None

    if politica == "RR":
        rr_indice = (rr_indice + 1) % len(listaPortasUP)
        porta_escolhida = listaPortasUP[rr_indice]
    elif politica == "LC":
        porta_escolhida = min(
            listaPortasUP, key=lambda porta: servidores[porta]["conexoes"]
        )

    # incrementa a contagem de conexoes do servidor escolhido
    servidores[porta_escolhida]["conexoes"] += 1

    return porta_escolhida


def decrementar(porta):

    servidores[porta]["conexoes"] -= 1


def marcar_status(porta, status):
    antigo = servidores[porta]["status"]
    if antigo != status:
        print(f"servidor {porta}: {antigo} -> {status}")
    servidores[porta]["status"] = status


def processar(msg):

    # fragmenta e processa os fragmentos da mensagem
    partes = msg.split()
    comando = partes[0]
    if comando == "ESCOLHER":
        politica = partes[1]
        porta = escolher(politica)
        if porta is None:
            return "NENHUM"
        return f"{servidores[porta]['ip']} {porta}"
    elif comando == "DECREMENTAR":

        porta = int(partes[1])
        decrementar(porta)
        return "OK"

    elif comando == "STATUS":
        porta = int(partes[1])
        status = partes[2]
        marcar_status(porta, status)
        return "OK"

    return "ERRO"


def main():

    # uso: python3 tabela.py <porta_tabela> <porta1> <porta2> ...
    porta_tabela = int(sys.argv[1])

    args = sys.argv[2:]

    # pra cada uma das portas passadas, cria um servidor com ip
    for k in range(0, len(args), 1):
        servidores[int(args[k])] = {"ip": "127.0.0.1", "conexoes": 0, "status": "UP"}

    tabela = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tabela.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    tabela.bind(("", porta_tabela))
    tabela.listen(TAM_FILA)
    print(f"[TABELA] ouvindo na porta {porta_tabela}")

    # uma unica thread (o proprio codigo, pra evitar race conditions)
    while True:
        conn, addr = tabela.accept()
        msg = conn.recv(TAM_MAX).decode()
        resposta = processar(msg)
        conn.sendall(resposta.encode())
        conn.close()


if __name__ == "__main__":
    main()
