# Conectores dos módulos

Cada módulo (barra, anel, sensor, servo) liga na placa por um conector pequeno, com chave e cabo pronto. Dá para trocar e testar uma peça de cada vez, sem solda, o que também ajuda nas oficinas.

Escolha inicial, ainda sem as peças em mãos. Os itens *a confirmar* dependem de medir.

Os módulos de luz passam a usar **4 vias**, com identificação automática: ver [modulos-plug-and-play.md](modulos-plug-and-play.md). O kit de 3 vias descrito abaixo serve para testes e para módulos sem identificação.

## Conector escolhido

Kit de cabos de 3 vias com conector de plástico branco, fios vermelho, preto e branco, peça fêmea (no cabo) e macho (para a placa), com os terminais já crimpados. Pelas fotos, é da família JST, de 3 pinos e com chave de encaixe.

| Item | Valor |
|---|---|
| Vias | 3 |
| Cabo | Fios vermelho, preto e branco, ponta livre para soldar no módulo |
| Lado da placa | Macho de 3 pinos, para solda (furo passante) |
| Polarizado | Sim, não encaixa invertido |
| Tipo exato | *A confirmar*: parece JST XH (passo de 2,54 mm) ou JST PH (passo de 2,0 mm) |

Para confirmar, meça com paquímetro a distância entre dois pinos vizinhos: perto de 2,5 mm é XH, perto de 2,0 mm é PH. Essa medida define a pegada na placa, então anote o resultado aqui antes de fechar o desenho dela.

Corrente por via (valores típicos de catálogo, conferir no do fornecedor):

| Família | Corrente | Fio indicado |
|---|---|---|
| JST XH | cerca de 3 A | 22 a 28 AWG |
| JST PH | cerca de 2 A | 26 a 30 AWG |

Isso atende os módulos de luz (até cerca de 1 A num anel de 16, no pior caso), os sensores e um servo pequeno. Tração, direção e bateria usam correntes muito maiores e devem ir em bornes de parafuso ou conectores de potência, como XT30 ou XT60.

## Cores e pinos (proposta)

| Pino | Cor | Sinal |
|---|---|---|
| 1 | Preto | GND |
| 2 | Vermelho | +5 V |
| 3 | Branco | Dados |

Preto é sempre GND, vermelho é sempre +5 V e branco é sempre sinal. Vale para qualquer módulo de 3 fios. Os módulos de luz acrescentam um quarto pino, o ID.

Cuidados:

- Servos de hobby têm ordem própria (sinal, +5 V, GND) e outro conector. Use um adaptador ou um cabo marcado.
- O sensor VL53L3CX e o INA219 usam I2C e precisam de 4 fios (SDA, SCL, alimentação e GND). Use um conector de 4 vias da mesma família, com capa de outra cor.
- Módulos de 3,3 V não devem usar o conector de 5 V. Se houver algum, escolha outra família ou marque o cabo.
- Acima de 30 cm o sinal de dados dos LEDs começa a falhar. Use cabos curtos e o conversor de nível descrito em [modulos-de-luz.md](modulos-de-luz.md).

## Montagem do cabo

1. Corte o cabo no tamanho necessário, com uma folga para a vibração.
2. Solde no módulo, com um tubo termo-retrátil em cada fio e outro maior cobrindo a solda.
3. Prenda o cabo perto do conector (abraçadeira ou cola quente), para que um puxão não arranque a solda.
4. Etiquete as duas pontas com o nome do módulo, como "SETA ESQ" ou "FAROL".
5. Antes de ligar, teste com o multímetro a continuidade de cada fio e a ausência de curto entre 5 V e GND.

## Próximos passos

1. Medir o passo e o tamanho do conector e anotar o tipo exato aqui.
2. Escolher o conector de 4 vias (I2C) e o de potência (tração e direção).
3. Incluir as pegadas dos conectores na placa (`hardware/placa/`).
4. Desenhar suportes e passagens de cabo nas peças 3D.
5. Atualizar os esquemas de montagem com os conectores e as cores.

## Licença

CC BY-SA 4.0, como o resto de `hardware/`.
