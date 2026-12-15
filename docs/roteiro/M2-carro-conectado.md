# M2 Carro conectado (01/03 a 31/03/2027)

Meta: o app comanda o carro de verdade, com parada de segurança confiável.

| Código | Tarefa | Área | Tam. | Perfil | 1ª |
|---|---|---|---|---|---|
| T-040 | Separar o firmware antigo em arquivos (`firmware/raptor_fw/`) sem mudar o comportamento | firmware | G | EC | |
| T-041 | Servidor WebSocket no firmware com `oi`, `ola`, `ligar`, `cmd`, `parar`, `estado` | firmware | G | EC | |
| T-042 | Parada por falta de sinal em 500 ms (e teste na bancada) | firmware | M | EC | |
| T-043 | Um só controle por vez e erro `OCUPADO` | firmware | P | EC | |
| T-044 | Modo oficina: limite de tração e de velocidade da direção | firmware | M | EC | |
| T-045 | `TransporteWebSocket` no app, com reconexão e medição de latência | nucleo | M | ES | |
| T-046 | Assistente de conexão em 3 passos (ligar, entrar na rede, pronto) | app | M | ES | |
| T-047 | Teste de latência de 10 minutos e relatório (`docs/relatorios/`) | firmware | M | EC | |
| T-048 | Nome da rede `RaptorBaja-XXXX` e senha por carro, com etiqueta para imprimir | firmware | P | EC | sim |
| T-049 | Corrigir pinos de boot (GPIO 2, 5 e 15): diodo, resistor, ou outra solução. Poder gravar sem desconectar cabos | hardware | G | EC | |
| T-050 | Decidir o tipo de direção (passo ou Escap) e calibrar | hardware | G | EC | |
| T-051 | Teste de integração: app com carro falso e com carro real, mesma sequência de mensagens | protocolo | M | ES, EC | |
| T-052 | Registrar as decisões 0001 a 0006 como aceitas (ou ajustadas) | docs | P | Todos | |
