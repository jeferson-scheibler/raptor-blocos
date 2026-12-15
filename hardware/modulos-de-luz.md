# Módulos de luz: sinaleiras e farol

Primeiras definições dos materiais para as luzes do mini baja. Os três módulos são LEDs **WS2812 endereçáveis** (cada LED aceita cor e brilho próprios, em uma só linha de dados).

Estado: **definição inicial**. Nada aqui foi montado nem testado com os anéis. Itens marcados com *a confirmar* dependem de medir a peça real.

## Módulos escolhidos

| Módulo | LEDs | Formato | Dimensões (dados da loja) | Estado |
|---|---|---|---|---|
| WS2812B anel de 16 | 16 | Anel | Externo 44 mm, interno 32,6 mm | Escolhido, não montado |
| WS2812B anel de 12 | 12 | Anel | Externo 50 mm, interno 35 mm | Escolhido, não montado |
| WS2812B barra de 8 | 8 | Barra | 55 x 10,5 x 3,2 mm | Já usado nos piscas, funcionando em simulação |

Todos usam LED 5050 (5 x 5 mm), 5 V e 0,3 W por LED (cerca de 60 mA no máximo). Atenção: o anel de 12 é **maior** que o de 16, porque os LEDs dele ficam mais espaçados.

**Conferir:** a barra de 8 foi registrada antes como 57,2 x 10,5 x 2,6 mm (medida das peças do carro), e a loja informa 55 x 10,5 x 3,2 mm. Pode ser outro modelo. Meça a peça em mãos com paquímetro antes de desenhar ou imprimir os suportes, e anote aqui o valor medido.

Nas fotos de loja, os anéis têm furos de fixação e pontos de solda para entrada (DIN, 5 V, GND) e saída (DOUT) de dados.

## O que os datasheets dizem

Fontes: datasheet do **WS2812B** (World Semi), que vale para estes módulos, e o datasheet do **WS2812** antigo, que a loja linka mas **não** se aplica a eles (veja o aviso abaixo). Os PDFs não foram copiados para o repositório, por serem do fabricante: baixe em world-semi.com.

| Item | WS2812B (vale) | Consequência no projeto |
|---|---|---|
| Alimentação | 4,5 a 5,5 V de operação, máximo absoluto de 5,3 V no VDD | Acertar o LM2596 em **5,0 V** com multímetro. Acima de 5,3 V pode queimar os LEDs |
| Nível alto de dados | 0,7 x VDD, ou seja, **3,5 V** com 5 V de alimentação | Os 3,3 V da ESP32 ficam abaixo do mínimo. Funciona em fio curto, mas o certo é um **conversor de nível** (74AHCT125) |
| Velocidade | 800 kbit/s, 1,25 us por bit (mais ou menos 150 ns) | O driver RMT do firmware precisa respeitar esses tempos |
| Tempos | 0: alto 0,35 us, baixo 0,9 us. 1: alto 0,9 us, baixo 0,35 us | Conferido: o firmware atual usa 0,4 us alto e 0,8 us baixo para o bit 0, e 0,8 us alto e 0,4 us baixo para o bit 1 (1,2 us por bit), dentro da tolerância de mais ou menos 150 ns |
| Reinício | Linha em nível baixo por mais de 50 us | Esperar 50 us entre quadros |
| Dados | 24 bits por LED, ordem **verde, vermelho, azul** (GRB), bit mais alto primeiro | Atenção ao ordenar as cores no código |
| Ligação em série | DOUT de um módulo no DIN do próximo, o sinal é refeito em cada LED | Pode encadear os anéis sem peças extras |
| Proteção | Tem proteção contra ligar o 5 V invertido | Mesmo assim, confira a polaridade |
| Temperatura de trabalho (loja) | -20 a 50 graus C | Cuidado com o sol direto e a caixa fechada |

**Aviso:** o datasheet que a loja linka (`WS2812-Datasheet.pdf`) é do WS2812 antigo, de 6 pinos, com alimentação de 6 a 7 V e tempos diferentes (por exemplo, 1: alto 0,7 us, baixo 0,6 us). Os módulos desta lista são **WS2812B**, de 4 pinos e 5 V. Use sempre o datasheet do WS2812B.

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

- **Linha de dados:** o datasheet pede no mínimo 3,5 V no DIN com alimentação de 5 V, e a ESP32 entrega 3,3 V. Funciona em fio curto, mas no carro, com cabos mais longos e vários módulos, use um **conversor de nível** (74AHCT125 ou 74HCT245) no sinal.
- **Resistor de 330 ohm** em série no primeiro DIN de cada linha.
- **Capacitor de 1000 uF** perto da entrada de 5 V das luzes, e de 100 nF junto a cada módulo.
- **GND primeiro:** ligue o GND antes do sinal e do 5 V, e desligue o carro antes de soldar.
- **Uma linha de dados por função** (setas, faróis) deixa os efeitos independentes e evita atrasos. A ESP32 tem vários canais RMT.
- **Evite o GPIO 5 para os novos módulos:** é um pino de boot e atrapalha a gravação (tarefa T-049). Escolher pinos livres, como o 16 ou o 19, depois de conferir a [pinagem](pinagem.md).
- Cada módulo liga por conector de 3 vias, descrito em [conectores.md](conectores.md).
- Proteger a entrada com fusível, e isolar bem as soldas, porque o carro vibra.

## Para a próxima etapa

1. Medir os módulos reais (espessura, furos e posição da entrada de dados) e conferir as dimensões da loja.
2. Decidir o papel de cada módulo (tabela de uso proposto).
3. Desenhar as peças 3D: suporte e lente do anel (PLA transparente ou difusor), seguindo o estilo de `hardware/caixas-3d/gera_fita.py`.
4. Estender o firmware: segundo canal de LEDs e efeitos de farol (aceso, posição, alerta).
5. Definir os blocos do app: cor, brilho e efeito do farol, além de seta e pisca-alerta.
6. Testar o consumo real e fechar o brilho padrão.

## Licença

CC BY-SA 4.0, como o resto de `hardware/`.
