# Módulos de luz: sinaleiras e farol

Definição inicial dos materiais das luzes do mini baja. Os três módulos usam LEDs WS2812 endereçáveis: cada LED recebe cor e brilho próprios por uma única linha de dados.

Nada aqui foi montado nem testado com os anéis. Os itens marcados *a confirmar* dependem de medir a peça real.

## Módulos escolhidos

| Módulo | LEDs | Formato | Dimensões (dados da loja) | Estado |
|---|---|---|---|---|
| WS2812B anel de 16 | 16 | Anel | Externo 44 mm, interno 32,6 mm | Escolhido, não montado |
| WS2812B anel de 12 | 12 | Anel | Externo 50 mm, interno 35 mm | Escolhido, não montado |
| WS2812B barra de 8 | 8 | Barra | 55 x 10,5 x 3,2 mm | Já usado nos piscas, funcionando em simulação |

Todos usam LED 5050 (5 x 5 mm), 5 V e 0,3 W por LED (cerca de 60 mA no máximo). O anel de 12 é maior que o de 16, porque os LEDs dele ficam mais afastados.

A barra de 8 foi registrada antes como 57,2 x 10,5 x 2,6 mm (medida das peças do carro), e a loja informa 55 x 10,5 x 3,2 mm. Pode ser outro modelo; por isso, meça a peça com paquímetro antes de desenhar os suportes e anote o valor aqui.

Nas fotos da loja, os anéis têm furos de fixação e pontos de solda para a entrada (DIN, 5 V, GND) e a saída (DOUT) de dados.

Na traseira há ainda um painel de matrizes 32 x 8 com MAX7219, que não é WS2812 e tem porta própria (ver [modulos-plug-and-play.md](modulos-plug-and-play.md)). A divisão atual das luzes também está naquele documento.

## O que os datasheets dizem

O *datasheet* do WS2812B (World Semi) vale para estes módulos. A loja também indica o link do *datasheet* do WS2812 antigo, que não vale (veja o aviso abaixo). Os PDFs do fabricante não estão no repositório e podem ser baixados em world-semi.com.

| Item | WS2812B | Consequência no projeto |
|---|---|---|
| Alimentação | 4,5 a 5,5 V de operação, máximo absoluto de 5,3 V no VDD | Ajustar o LM2596 em 5,0 V com multímetro. Acima de 5,3 V os LEDs podem queimar |
| Nível alto de dados | 0,7 x VDD, ou seja, 3,5 V com 5 V de alimentação | Os 3,3 V da ESP32 ficam abaixo do mínimo. Funciona em fio curto, mas o correto é um conversor de nível (74AHCT125) |
| Velocidade | 800 kbit/s, 1,25 us por bit (mais ou menos 150 ns) | O driver RMT do firmware precisa respeitar esses tempos |
| Tempos | Bit 0: alto 0,35 us, baixo 0,9 us. Bit 1: alto 0,9 us, baixo 0,35 us | O firmware usa 0,4 us e 0,8 us para o bit 0 e 0,8 us e 0,4 us para o bit 1 (1,2 us por bit), dentro da tolerância |
| Reinício | Linha em nível baixo por mais de 50 us | Esperar 50 us entre quadros |
| Dados | 24 bits por LED, na ordem verde, vermelho, azul (GRB), bit mais alto primeiro | Cuidar da ordem das cores no código |
| Ligação em série | DOUT de um módulo no DIN do próximo, e cada LED refaz o sinal | Os anéis podem ser encadeados sem peças extras |
| Proteção | Protege contra 5 V invertido | Conferir a polaridade mesmo assim |
| Temperatura (loja) | -20 a 50 graus C | Evitar sol direto e caixa fechada |

O *datasheet* que a loja linka (`WS2812-Datasheet.pdf`) é do WS2812 antigo, de 6 pinos, com alimentação de 6 a 7 V e outros tempos (por exemplo, bit 1 com 0,7 us alto e 0,6 us baixo). Os módulos desta lista são WS2812B, de 4 pinos e 5 V.

## Uso proposto (a confirmar)

| Função | Módulo | Motivo |
|---|---|---|
| Sinaleira (seta), dianteira e traseira | Barra de 8 | Formato comprido, bom para seta correndo. O firmware atual já faz assim |
| Farol principal | Anel de 16 | Mais LEDs e área maior, no formato de farol redondo |
| Farol auxiliar ou luz de posição | Anel de 12 | Compacto, serve para luz diurna ou de posição |

Se a divisão mudar, basta trocar a tabela. O firmware não depende dela.

## O que o firmware atual já tem

- Duas barras de 8 no pino 5 da ESP32, ligadas em sequência.
- Resistor de 330 ohm no sinal e capacitor de 1000 uF no 5 V.
- Pisca âmbar (255, 170, 0), brilho 160 de 255, correndo de dentro para fora.
- Código por RMT do núcleo 3.x do ESP32, sem biblioteca. Os ajustes estão em `TEM_FITA` e `FITA_*`, em `firmware/mini_baja_v0/mini_baja.ino`.
- O farol atual é de LED comum de 12 V, com um módulo D4184 (pino 17). Os anéis seriam um farol novo, em paralelo ou no lugar.

## Corrente

Cada LED pode puxar até cerca de 60 mA em branco total (20 mA por cor). No pior caso, em 5 V:

| Módulo | Branco total | Brilho 160 de 255 |
|---|---|---|
| Barra de 8 | cerca de 0,48 A | cerca de 0,30 A |
| Anel de 12 | cerca de 0,72 A | cerca de 0,45 A |
| Anel de 16 | cerca de 0,96 A | cerca de 0,60 A |

O ramal de 5 V do LM2596 tem porta-fusível de 2 A e alimenta a ESP, o sensor, as fitas e o servo do aerofólio. Duas barras, um anel de 16 e um de 12 em brilho cheio passam de 2,6 A. Por isso:

- Limitar o brilho no firmware (padrão entre 40 e 60 por cento).
- Não acender tudo em branco ao mesmo tempo.
- Medir o consumo real com o INA219 antes de subir o brilho.
- Se faltar corrente, usar um segundo regulador de 5 V só para as luzes, com o GND em comum.

## Ligação elétrica

- **Linha de dados:** com 5 V de alimentação o DIN pede 3,5 V no mínimo e a ESP32 entrega 3,3 V. Em fio curto funciona. No carro, com cabos longos e vários módulos, use um conversor de nível (74AHCT125 ou 74HCT245).
- **Resistor de 330 ohm** em série no primeiro DIN de cada linha.
- **Capacitor de 1000 uF** na entrada de 5 V das luzes e de 100 nF em cada módulo.
- **GND primeiro:** ligue o GND antes do sinal e do 5 V, e desligue o carro antes de soldar.
- **Uma linha de dados por função** (setas, faróis) mantém os efeitos independentes. A ESP32 tem vários canais RMT.
- **Não use o GPIO 5 nos módulos novos.** Ele é pino de boot e atrapalha a gravação (tarefa T-049). Prefira pinos livres, como o 16 ou o 19, depois de conferir a [pinagem](pinagem.md).
- Cada módulo liga por um conector de 4 vias, com as proteções descritas em [modulos-plug-and-play.md](modulos-plug-and-play.md).
- Proteja a entrada com fusível e isole bem as soldas, porque o carro vibra.

## Próximos passos

1. Medir os módulos reais (espessura, furos, posição da entrada de dados) e comparar com os dados da loja.
2. Decidir o papel de cada módulo.
3. Desenhar as peças 3D (suporte e lente do anel, em PLA transparente ou com difusor), no estilo de `hardware/caixas-3d/gera_fita.py`.
4. Estender o firmware com um segundo canal de LEDs e efeitos de farol (aceso, posição, alerta).
5. Definir os blocos do app: cor, brilho e efeito do farol, além de seta e pisca-alerta.
6. Medir o consumo real e fechar o brilho padrão.

## Licença

CC BY-SA 4.0, como o resto de `hardware/`.
