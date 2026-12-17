# Módulos de luz plug and play

Desenho das portas, dos módulos de luz (conector de 4 vias, com identificação automática) e do painel de matrizes da traseira. É um projeto no papel: nada foi montado nem medido. Os itens *a confirmar* dependem de bancada.

![Montagem proposta das luzes, vista de cima](imagens/montagem-luzes.png)

## Visão geral

Cada luz é um módulo independente, com porta e cabo próprios. Uma falha não apaga as vizinhas, e qualquer peça pode ser trocada sozinha.

| Porta | Função | Módulo | Saída do 74HCT238 |
|---|---|---|---|
| 1 | Farol esquerdo | Anel de 16 ou de 12, à escolha do aluno | Y0 |
| 2 | Seta dianteira esquerda | Barra de 8 | Y1 |
| 3 | Seta dianteira direita | Barra de 8 | Y2 |
| 4 | Farol direito | Anel de 16 ou de 12, à escolha do aluno | Y3 |
| 5 | Seta traseira esquerda | Barra de 8 | Y4 |
| 6 | Seta traseira direita | Barra de 8 | Y5 |
| 7 | Ré, freio e mensagens | Painel de matrizes 32 x 8 (MAX7219) | Y6 (dados) |
| Reserva | Livre | | Y7 |

## Pinos

A ESP32 não tem um pino livre para cada porta. Por isso, o **74HCT238** envia o mesmo sinal de dados para uma porta de cada vez, escolhida por três pinos de seleção. Como o LED guarda a cor, atualizar as portas em sequência leva poucos milissegundos.

| Sinal | GPIO | Ligação |
|---|---|---|
| Dados | 18 | Entrada de habilitação não invertida do 74HCT238, com 10 k para GND |
| Seleção A, B e C | 21, 17 e 16 (*16 a confirmar* na T7) | Entradas A, B e C do 74HCT238 |
| Relógio do painel | 2 | 74AHCT125, com 10 k para GND |
| Seleção do painel | 5 | 74AHCT125, com 10 k para 3,3 V |

Esses pinos pertencem hoje às setas, ao farol, à luz de ré e à fita (ver [pinagem](pinagem.md)), e ficam livres quando os módulos novos substituírem aquelas luzes. Os pinos 2 e 5 são lidos pela ESP32 na inicialização, e por isso a gravação e a partida precisam ser testadas.

## Conectores

JST XH, a confirmar depois de medir o kit de 3 vias que já temos.

**Módulos de luz, 4 vias**

| Pino | Cor | Sinal |
|---|---|---|
| 1 | Preto | GND |
| 2 | Vermelho | +5 V |
| 3 | Branco | Dados |
| 4 | Amarelo | ID |

**Painel, 5 vias**

| Pino | Sinal |
|---|---|
| 1 | GND |
| 2 | +5 V |
| 3 | Dados (DIN) |
| 4 | Relógio (CLK) |
| 5 | Seleção (CS) |

O número de vias diferente impede que uma barra seja encaixada na porta do painel. Os três primeiros pinos dos módulos de luz seguem a convenção de [conectores.md](conectores.md).

## Identificação

Cada módulo tem um resistor entre o ID e o GND. A placa tem um resistor de 10 k entre o ID e 3,3 V, e dois ADS1115 (I2C, endereços 0x48 e 0x49) leem a tensão das seis portas de luz. Não gasta nenhum pino novo da ESP32 e não conflita com o VL53L3CX (0x29) nem com o INA219 (0x40).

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
- O painel não tem identificação: ele tem porta própria, e o MAX7219 não informa se está conectado.
- Um resistor de 1 k em série entre o conector e o ADS1115 protege a entrada caso 5 V encostem no ID.

## Proteção na placa

```
12 V --- fusível 3 A --- regulador 5 V só das luzes --- TVS SMBJ5.0A --- 1000 uF --- +5 V

Cada porta de luz:
  +5 V ------------ PTC 1,1 A ------------> pino 2
  74HCT238 (Yn) --- 330 ohm --------------> pino 3
  ADS1115 --- 1 k --+---------------------> pino 4
  3,3 V ----- 10 k -+
  GND ------------------------------------> pino 1

Porta do painel:
  +5 V ------------ PTC 1,5 A ------------> pino 2
  74HCT238 (Y6) --- 100 ohm --------------> pino 3
  GPIO 2 --- 74AHCT125 --- 100 ohm -------> pino 4
  GPIO 5 --- 74AHCT125 --- 100 ohm -------> pino 5
  GND ------------------------------------> pino 1
```

O 74HCT238 e o 74AHCT125 são alimentados pelos 5 V das luzes e entendem os 3,3 V da ESP32.

| Risco | Proteção | Limite dela |
|---|---|---|
| Regulador com defeito ou desajustado | Regulador de saída fixa (ou com o ajuste travado), fusível e TVS | O TVS segura um pico e ajuda a queimar o fusível, mas não garante os LEDs contra 12 V contínuos |
| Curto em cabo ou módulo | PTC por porta | Leva alguns instantes para atuar e varia com a temperatura |
| Polaridade invertida | MOSFET P na entrada de cada módulo | Só protege a entrada, e não os dados |
| Pico ou retorno pelos dados | Resistor em série em cada linha | Proteção básica |
| Consumo excessivo | Limite de brilho no firmware | Depende do firmware estar correto |

O regulador das luzes é separado do LM2596 da ESP32, para que um curto nas luzes não desligue o controle do carro. O GND é comum aos dois.

## Consumo

| Carga | Pior caso |
|---|---|
| Quatro barras de 8 e dois anéis de 16 (64 LEDs em branco total) | cerca de 3,8 A |
| Painel com os 256 LEDs no brilho máximo | cerca de 1,3 A (*a confirmar* medindo) |

O firmware limita os módulos de luz a 1,5 A e reduz a intensidade do painel. Mesmo assim, o regulador deve suportar **4 A ou mais**, para haver folga.

## Painel de matrizes

Quatro matrizes 8 x 8 com MAX7219, formando 32 x 8 pontos vermelhos.

- **Em ré:** mostra o aviso de ré, que tem prioridade sobre o que o aluno configurou.
- **Freando:** acende uma faixa.
- **No resto do tempo:** mostra o texto ou o desenho que o aluno escolher.

Meça o espaço na traseira antes de desenhar o suporte. O conjunto costuma ter cerca de 13 cm por 3 cm (*a confirmar*).

## Módulo

Cada módulo leva uma plaquinha e um suporte impresso em 3D:

- conector de entrada de 4 vias;
- MOSFET P na entrada de 5 V (AO3401, ou NDP6020P para solda em furo passante);
- capacitores de 100 uF e 100 nF;
- resistor de identificação;
- etiqueta com o tipo do módulo;
- furo ou presilha para segurar o cabo.

## Regras de uso

- Ligar e desligar módulos **apenas com o carro desligado**. O conector não garante que o GND encoste primeiro.
- Prender o cabo perto do conector, por causa da vibração.

## Lista de compras

Seis módulos de luz e o painel, sem sobras. Conferir o que já existe no estoque.

| Item | Quantidade |
|---|---|
| Cabos JST XH de 4 vias e de 5 vias | 6 e 1 |
| Conectores macho JST XH de 4 vias | 12 (mais 1 para cada anel extra) |
| Conectores macho JST XH de 5 vias | 2 |
| Barras de 8 | 4 (há 2 registradas na lista de materiais) |
| Anéis de 16 e de 12 | 2 de cada, para permitir qualquer combinação (há 1 de cada) |
| Painel MAX7219 de 4 matrizes | 1 |
| 74HCT238 e 74AHCT125 | 1 de cada |
| ADS1115 (módulo) | 2 |
| Regulador 5 V de 4 A ou mais | 1 |
| TVS SMBJ5.0A | 1 |
| Porta-fusível e fusível de 3 A | 1 |
| PTC de 1,1 A e de 1,5 A | 6 e 1 |
| MOSFET P (AO3401 ou NDP6020P) | 1 por módulo de luz |
| Capacitor de 1000 uF | 1 |
| Capacitores de 100 uF e de 100 nF | 1 de cada por módulo, mais 100 nF para cada circuito integrado |
| Resistores de 330 ohm e de 1 k (portas de luz) | 6 de cada |
| Resistores de 100 ohm (painel) | 3 |
| Resistores de 10 k (1%) | 9, mais 1 para cada anel de 16 |
| Resistores de 2,2 k (1%) | 1 por barra |
| Resistores de 4,7 k (1%) | 1 por anel de 12 |

## Antes de fabricar

1. Montar o 74HCT238 em protoboard com uma barra e um anel.
2. Conferir as tensões de identificação com o multímetro.
3. Provocar um curto de propósito e ver o PTC atuar.
4. Medir o consumo real e fechar o limite de brilho.
5. Testar o sinal com o cabo mais longo do carro.
6. Testar o painel e conferir a partida e a gravação da ESP32 com os pinos 2 e 5 ligados.

## O que muda no software

- Firmware: seleção da porta antes de cada envio, leitura dos ADS1115 ao ligar, escrita no MAX7219, prioridade do aviso de ré e limite de brilho.
- Protocolo: o campo `tem` passa a informar o módulo de cada porta, e surgem mensagens para texto e desenho do painel.
- App: tela que mostra o que foi reconhecido, com botão "testar" em cada porta, e blocos "passar texto", "mostrar desenho" e "apagar painel".

## Licença

CC BY-SA 4.0, como o resto de `hardware/`.
