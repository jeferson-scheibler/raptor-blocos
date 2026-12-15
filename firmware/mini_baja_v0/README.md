# mini_baja_v0

Cópia do firmware atual do mini baja, de dezembro de 2026. É a base do firmware novo.

## Arquivos

| Arquivo | O que é |
|---|---|
| `mini_baja.ino` | Programa principal (ajustes, pinos, controle, rotas HTTP) |
| `pagina.h` | Página HTML da tela de controle do celular |
| `app.h` | Ícones e fontes embutidos. **Gerado** por `firmware/gerador_da_tela/gera_app.py`, não edite à mão |

## O que ele faz

- Cria a rede Wi-Fi `MiniBaja` (senha em `WIFI_SENHA`) e serve a tela de controle.
- Tração, direção (passo ou Escap, escolhido por `DIRECAO_PASSO`), setas, farol, luz de ré, buzzer e bipe de ré.
- Sensor frontal VL53L3CX: bloqueia a frente a 40 cm, alerta a 120 cm.
- Fitas WS2812 de pisca, medição de bateria pelo INA219.
- Parada sem sinal em 500 ms (`TEMPO_SEM_SINAL_MS`).
- Chave de sessão por controle: quem liga recebe uma chave, e só ela comanda.

## Rotas HTTP

| Rota | Método | Para que serve |
|---|---|---|
| `/` | GET | Tela de controle |
| `/ajustes` | POST | Capacidades do carro (direção, sensor, curso) |
| `/ligar` | POST | Liga e devolve a chave de sessão |
| `/comando` | POST | `v` tração e `s` direção, de -100 a 100, mais `k` com a chave |
| `/pisca` | POST | `e`, `d`, `f` (0 ou 1) e `m=1` para trocar o modo do farol |
| `/centralizar` | POST | Refaz o zero da direção |
| `/curso` | POST | Ângulo máximo da direção |
| `/parar` | POST | Para tudo, de qualquer sessão |

## Como vira o firmware novo

Ver [docs/arquitetura.md](../../docs/arquitetura.md), seção 7, e as tarefas T-040 a T-044.

## Mudanças em relação ao original

- `TESTE_DRIVER` foi para `0`, para um firmware que sai do repositório não ficar em modo de teste.
