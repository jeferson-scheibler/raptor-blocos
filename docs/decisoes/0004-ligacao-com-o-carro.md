# 0004 Wi-Fi do carro com WebSocket, USB como plano B

- Estado: Proposta
- Data: 2026-12-15

## Contexto

O carro hoje cria a própria rede Wi-Fi e serve uma página pelo celular. Queremos reaproveitar isso, mas com um canal melhor para um programa que manda estado várias vezes por segundo.

## Opções

| Opção | Prós | Contras |
|---|---|---|
| Wi-Fi do carro, HTTP por consulta (como hoje) | Já funciona | Mais lento, cada comando abre uma requisição |
| **Wi-Fi do carro, WebSocket** | Canal aberto, baixa latência, mensagens nos dois sentidos | Biblioteca extra no firmware |
| Wi-Fi do roteador | Computador mantém a internet | Depende da rede do local |
| USB serial | Muito confiável, grava firmware | Cabo |
| Bluetooth BLE | Sem cabo | Suporte ruim em computadores, pareamento confuso |

## Decisão

WebSocket no Wi-Fi do carro como principal. USB serial como plano B e para atualizar o firmware (pós-MVP, mas o protocolo já é pensado para funcionar sobre qualquer canal). Bluetooth fica fora.

## Consequências

- O computador perde a internet durante o uso. Os guias devem avisar.
- O carro aceita um controle por vez.
- Tela do celular continua existindo (HTTP) para controle manual e testes.
