# Módulos de luz: sinaleiras e farol

Primeiras definições dos materiais para as luzes do mini baja. Os três módulos são LEDs **WS2812 endereçáveis** (cada LED aceita cor e brilho próprios, em uma só linha de dados).

Estado: **definição inicial**. Nada aqui foi montado nem testado com os anéis. Itens marcados com *a confirmar* dependem de medir a peça real.

## Módulos escolhidos

| Módulo | LEDs | Formato | Dimensões | Estado |
|---|---|---|---|---|
| WS2812 anel de 16 | 16 | Anel | *a medir* (modelos comuns têm cerca de 44 mm de diâmetro externo) | Escolhido, não montado |
| WS2812 anel de 12 | 12 | Anel | *a medir* (modelos comuns têm cerca de 37 mm de diâmetro externo) | Escolhido, não montado |
| WS2812 barra de 8 | 8 | Barra | 57,2 x 10,5 x 2,6 mm (CJMCU, medida do carro atual) | Já usado nos piscas, funcionando em simulação |

Nas fotos de loja, os anéis têm furos de fixação e pontos de solda para entrada (DIN, 5 V, GND) e saída (DOUT) de dados.

## Uso proposto (a confirmar)

| Função | Módulo sugerido | Motivo |
|---|---|---|
| Sinaleira (seta), dianteira e traseira | Barra de 8 | Formato comprido, boa para o efeito de seta correndo. É o que o firmware atual já faz |
| Farol principal | Anel de 16 | Mais LEDs e área maior, forma de farol redondo |
| Farol auxiliar ou luz de posição | Anel de 12 | Compacto, serve para luz de condução diurna ou de posição |

Se a divisão for outra (por exemplo, anel de seta circular), basta trocar a tabela. Nenhuma mudança de firmware depende disso.

## O que o firmware atual já tem

- Duas barras de 8 no pino 5 da ESP32, ligadas em sequência (DOUT da primeira no DIN da segunda).
- Resistor de 330 ohm no sinal e capacitor de 1000 uF no 5 V.
- Cor do pisca âmbar (255, 170, 0), brilho 160 de 255, efeito de pisca correndo de dentro para fora.
- Código por RMT do núcleo 3.x do ESP32, sem biblioteca. Ajustes em `TEM_FITA`, `FITA_*` em `firmware/mini_baja_v0/mini_baja.ino`.
- O farol atual é de LED comum em 12 V, com um módulo D4184 (pino 17). Os anéis seriam um farol novo, em paralelo ou no lugar.

## Corrente (conferir antes de ligar)

Cada LED WS2812B pode puxar até cerca de 60 mA em branco total (20 mA por cor). Valores de pior caso, em 5 V:

| Módulo | Pior caso (branco total) | Com brilho 160 de 255 |
|---|---|---|
| Barra de 8 | cerca de 0,48 A | cerca de 0,30 A |
| Anel de 12 | cerca de 0,72 A | cerca de 0,45 A |
| Anel de 16 | cerca de 0,96 A | cerca de 0,60 A |

O ramal de 5 V do LM2596 hoje tem porta-fusível de 2 A e alimenta a ESP, o sensor, as fitas e o servo do aerofólio. Somando duas barras, um anel de 16 e um de 12 em brilho cheio passa de 2,6 A. Por isso:

- Limitar o brilho no firmware (padrão em torno de 40 a 60 por cento).
- Não acender tudo em branco ao mesmo tempo.
- Medir o consumo real com o INA219 antes de aumentar o brilho.
- Se precisar de mais, usar um segundo regulador de 5 V só para as luzes, com o GND em comum.

## Ligação elétrica (recomendações)

- **Linha de dados:** 3,3 V da ESP32 é o mínimo para o WS2812B alimentado em 5 V. Funciona em fio curto, mas no carro, com cabos mais longos e vários módulos, o certo é um **conversor de nível** (74AHCT125 ou 74HCT245) no sinal.
- **Resistor de 330 ohm** em série no primeiro DIN de cada linha.
- **Capacitor de 1000 uF** perto da entrada de 5 V das luzes, e de 100 nF junto a cada módulo.
- **GND primeiro:** ligue o GND antes do sinal e do 5 V, e desligue o carro antes de soldar.
- **Uma linha de dados por função** (setas, faróis) deixa os efeitos independentes e evita atrasos. A ESP32 tem vários canais RMT.
- **Evite o GPIO 5 para os novos módulos:** é um pino de boot e atrapalha a gravação (tarefa T-049). Escolher pinos livres, como o 16 ou o 19, depois de conferir a [pinagem](pinagem.md).
- Proteger a entrada com fusível, e isolar bem as soldas, porque o carro vibra.

## Para a próxima etapa

1. Medir os anéis reais (diâmetro externo, interno, espessura, furos) e anotar aqui.
2. Decidir o papel de cada módulo (tabela de uso proposto).
3. Desenhar as peças 3D: suporte e lente do anel (PLA transparente ou difusor), seguindo o estilo de `hardware/caixas-3d/gera_fita.py`.
4. Estender o firmware: segundo canal de LEDs e efeitos de farol (aceso, posição, alerta).
5. Definir os blocos do app: cor, brilho e efeito do farol, além de seta e pisca-alerta.
6. Testar o consumo real e fechar o brilho padrão.

## Licença

CC BY-SA 4.0, como o resto de `hardware/`.
