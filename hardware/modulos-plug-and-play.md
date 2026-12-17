# Módulos de luz plug and play

Desenho das portas e dos módulos de luz, com conector de 4 vias e identificação automática. É um projeto no papel: nada foi montado nem medido. Os itens *a confirmar* dependem de bancada.

## Visão geral

A placa tem quatro portas iguais. Cada porta alimenta uma cadeia de um ou mais módulos.

| Porta | Função sugerida | Módulos | GPIO de dados |
|---|---|---|---|
| 1 | Seta esquerda | Barra dianteira e barra traseira, em cadeia | 18 |
| 2 | Seta direita | Barra dianteira e barra traseira, em cadeia | 21 |
| 3 | Farol | Anel de 16 | 17 |
| 4 | Auxiliar | Anel de 12 | 16 (*a confirmar* na T7) |

Os pinos 18, 21 e 17 pertencem hoje aos módulos D4184 das setas e do farol (ver [pinagem](pinagem.md)). Ficam livres quando os módulos WS2812 substituírem aquelas luzes.

## Conector

JST XH de 4 vias, a confirmar depois de medir o kit de 3 vias que já temos.

| Pino | Cor | Na entrada do módulo | Na saída do módulo |
|---|---|---|---|
| 1 | Preto | GND | GND |
| 2 | Vermelho | +5 V | +5 V |
| 3 | Branco | DIN (dados) | DOUT (dados para o próximo) |
| 4 | Amarelo | ID | Sem ligação |

Os três primeiros pinos seguem a convenção de [conectores.md](conectores.md). Marque a entrada e a saída com cores diferentes na peça 3D.

## Identificação

Cada módulo tem um resistor entre o ID e o GND. A placa tem um resistor de 10 k entre o ID e 3,3 V, e um ADS1115 (I2C, endereço 0x48) lê a tensão das quatro portas. Não gasta nenhum pino novo da ESP32 e não conflita com o VL53L3CX (0x29) nem com o INA219 (0x40).

| Módulo | Resistor no módulo (1%) | Tensão esperada |
|---|---|---|
| Curto ou defeito | 0 | abaixo de 0,2 V |
| Barra de 8 | 2,2 k | 0,60 V |
| Anel de 12 | 4,7 k | 1,06 V |
| Anel de 16 | 10 k | 1,65 V |
| Reserva A | 22 k | 2,27 V |
| Reserva B | 47 k | 2,72 V |
| Porta vazia | sem resistor | 3,30 V |

Regras:

- A leitura é feita ao ligar o carro, com os LEDs apagados.
- Uma leitura fora das faixas deixa a porta desligada, com aviso no app.
- Em cadeia, apenas o primeiro módulo é reconhecido. Os dois módulos de uma cadeia devem ser do mesmo tipo.
- Um resistor de 1 k em série entre o conector e o ADS1115 protege a entrada caso 5 V encostem no ID.

## Proteção na placa

```
12 V --- fusível 3 A --- regulador 5 V só das luzes --- TVS SMBJ5.0A --- 1000 uF
                                                                          |
                         +------------------------------------------------+
                         |
                     por porta:  PTC 1,1 A ---------------------> pino 2 (+5 V)
   GPIO --- 74AHCT125 --- 330 ohm ------------------------------> pino 3 (dados)
             (10 k para GND na entrada do 74AHCT125)
   ADS1115 --- 1 k ----+----------------------------------------> pino 4 (ID)
   3,3 V ------ 10 k --+
                         GND comum -----------------------------> pino 1
```

| Risco | Proteção | Limite dela |
|---|---|---|
| Regulador com defeito ou desajustado | Regulador de saída fixa (ou com o ajuste travado), fusível e TVS | O TVS segura um pico e ajuda a queimar o fusível, mas não garante os LEDs contra 12 V contínuos |
| Curto em cabo ou módulo | PTC por porta | Leva alguns instantes para atuar e varia com a temperatura |
| Polaridade invertida | MOSFET P na entrada de cada módulo | Só protege a entrada, e não os dados |
| Pico ou retorno pelos dados | 74AHCT125, 330 ohm e 10 k | |
| Consumo excessivo | Limite calculado no firmware | Depende do firmware estar correto |

O regulador das luzes é separado do LM2596 da ESP32, para que um curto nas luzes não desligue o controle do carro. O GND é comum aos dois.

## Consumo

Com duas barras em cada seta, um anel de 16 e um de 12 são 60 LEDs, ou cerca de 3,6 A em branco total. O firmware calcula a corrente de cada quadro e reduz o brilho antes de passar de 1,5 A (*a ajustar* depois de medir).

## Módulo

Cada módulo leva uma plaquinha e um suporte impresso em 3D:

- conector de entrada e conector de saída;
- MOSFET P na entrada de 5 V (AO3401, ou NDP6020P para solda em furo passante);
- capacitores de 100 uF e 100 nF;
- resistor de identificação;
- etiqueta com o tipo do módulo;
- furo ou presilha para segurar o cabo.

## Regras de uso

- Ligar e desligar módulos **apenas com o carro desligado**. O conector não garante que o GND encoste primeiro.
- Prender o cabo perto do conector, por causa da vibração.
- Numa cadeia, se o primeiro módulo falhar, o seguinte também apaga.

## Lista de compras

Quantidades para quatro portas e seis módulos, sem sobras. Conferir o que já existe no estoque.

| Item | Quantidade |
|---|---|
| Cabos JST XH de 4 vias | 8 |
| Conectores macho JST XH de 4 vias | 16 |
| ADS1115 (módulo) | 1 |
| 74AHCT125 | 1 |
| Regulador 5 V de 3 A ou mais | 1 |
| TVS SMBJ5.0A | 1 |
| Porta-fusível e fusível de 3 A | 1 |
| PTC de 1,1 A | 4 |
| MOSFET P (AO3401 ou NDP6020P) | 6 |
| Capacitor de 1000 uF | 1 |
| Capacitores de 100 uF e de 100 nF | 6 de cada |
| Resistores de 330 ohm e de 1 k | 4 de cada |
| Resistores de 10 k (1%) | 8, mais 1 para cada anel de 16 |
| Resistores de 2,2 k (1%) | 1 por barra |
| Resistores de 4,7 k (1%) | 1 por anel de 12 |
| Barras de 8 | 4 (há 2 registradas na lista de materiais) |

## Antes de fabricar

1. Montar uma porta em protoboard com uma barra e um anel.
2. Conferir as tensões de identificação com o multímetro.
3. Provocar um curto de propósito e ver o PTC atuar.
4. Medir o consumo real e fechar o limite de brilho.
5. Testar o sinal com o cabo mais longo do carro.

## O que muda no software

- Firmware: um canal RMT por porta, leitura do ADS1115 ao ligar e limite de corrente.
- Protocolo: o campo `tem` passa a informar o módulo de cada porta.
- App: tela que mostra o que foi reconhecido, com botão "testar" em cada porta.

## Licença

CC BY-SA 4.0, como o resto de `hardware/`.
