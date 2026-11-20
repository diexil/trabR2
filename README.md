tudo que eu fiz ta explicado na minha parte do relatorio que a gente vai entregar (preencham com o q falta pls):

https://www.overleaf.com/project/6affbee3a20b33a01e0ad0a9/share#422a2b316b6393e9029086e97df2f6ceaf424f01adb909ef

coisas que faltam (foi o q a ia gerou, vale a pena verificar se tem algo a mais):

Pendências

1. Testes de falha e recuperação (importante pra provar que funciona)

Criar um kill_server.sh <porta> que derruba um servidor (ex.: fuser -k $1/tcp) pra simular queda.
Testar o cenário: derrubar um servidor com carga rodando → confirmar que o monitor marca DOWN e o LB para de mandar conexões pra ele.
Testar recuperação: subir o servidor de volta → confirmar que o monitor remarca UP sozinho e as conexões voltam.
Testar com as duas políticas (RR e LC) e com N variável.

2. Robustez (ajustes finos)

O monitor crasha se a tabela estiver indisponível (o consulta_tabela usa connect, que lança exceção). Envolver num try/except pra ele tolerar e continuar no próximo ciclo.
No parar.sh, limpar o logs/pids.txt depois de matar (> logs/pids.txt), pra não arriscar matar PID reusado numa próxima execução.

3. Logs

Definir o que cada componente loga (conexão recebida, servidor escolhido, status mudou) e garantir que vai pro arquivo certo. Lembrar do python3 -u pra não bufferizar.

4. Relatório LaTeX (máx. 4 páginas) — eu estou cuidando de arquitetura e protocolo. Falta dividir o resto entre o grupo:

Decisões de projeto, políticas de balanceamento, detecção de falhas, execução.
Fazer o diagrama da arquitetura.

5. Entrega final

Validar o sistema rodando nos servidores da DInf (headless, via SSH) — é lá que vai ser avaliado.
Empacotar o código-fonte em .tgz.
