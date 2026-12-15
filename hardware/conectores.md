# Conectores dos módulos

Para modularizar o carro, cada módulo (barra, anel, sensor, servo) liga na placa por um **conector pequeno, com chave e cabo pronto**. Assim dá para trocar, testar e montar uma peça de cada vez, sem solda, o que também facilita as oficinas.

Estado: **escolha inicial**, ainda sem peças em mãos para medir. Itens *a confirmar* dependem disso.

## Conector escolhido

Kit de cabos de 3 vias com conector de plástico branco, fios **vermelho, preto e branco** e peças fêmea (no cabo) e macho (para a placa), vendido pronto, com os terminais já crimpados. Pelas fotos, é da família **JST**, de 3 pinos, com chave de encaixe (só entra de um jeito).

| Item | Valor |
|---|---|
| Vias | 3 |
| Cabo | Fios vermelho, preto e branco, extremidade livre para soldar no módulo |
| Lado da placa | Conector macho de 3 pinos, para solda (furo passante) |
| Polarizado | Sim, tem chave e não encaixa invertido |
| Tipo exato | *a confirmar*: parece JST **XH (passo de 2,54 mm)** ou JST **PH (passo de 2,0 mm)** |

**Como confirmar:** meça com paquímetro a distância entre dois pinos vizinhos. Se der cerca de 2,5 mm, é XH. Se der cerca de 2,0 mm, é PH. Essa medida define a pegada (footprint) na placa de circuito, então anote o resultado aqui antes de fechar a placa.

### Corrente (valores típicos de catálogo, conferir no do fornecedor)

| Família | Corrente por via | Fio indicado |
|---|---|---|
| JST XH | cerca de 3 A | 22 a 28 AWG |
| JST PH | cerca de 2 A | 26 a 30 AWG |

Dá para os módulos de luz (até cerca de 1 A por anel de 16 no pior caso) e para sensores e servo pequeno. **Não serve** para tração, direção e bateria, que usam corrente muito maior: lá vão bornes de parafuso ou conectores próprios para potência (como XT30 ou XT60).

## Convenção de cores e pinos (proposta)

Padronizar para que todo módulo de 5 V use o mesmo cabo e a mesma ordem:

| Pino | Cor | Sinal |
|---|---|---|
| 1 | Preto | GND |
| 2 | Vermelho | +5 V |
| 3 | Branco | Dados (sinal) |

Regra: **preto sempre GND, vermelho sempre +5 V, branco sempre sinal.** Isso vale para as barras e anéis WS2812B, e para qualquer módulo novo de 3 fios.

Cuidados:

- Os **servos** de hobby têm ordem própria (sinal, +5 V, GND) e conector diferente. Não misturar: use um adaptador ou um cabo próprio, e marque o cabo.
- O **sensor VL53L3CX** e o **INA219** usam I2C e precisam de 4 fios (SDA, SCL, 5 V ou 3,3 V, GND): usar conector de 4 vias da mesma família, com outra cor de capa para não confundir.
- Módulos de **3,3 V** nunca no mesmo conector de 5 V. Se houver, use outra família ou marque com uma cor.
- Fios de **mais de 30 cm** perdem sinal nos dados dos LEDs: use cabos curtos e o conversor de nível descrito em [modulos-de-luz.md](modulos-de-luz.md).

## Montagem do cabo

1. Cabo com comprimento só o necessário, com uma folga para vibração.
2. Solda no módulo: tubo termo-retrátil em cada fio, depois um maior cobrindo a solda.
3. Prender o cabo perto do conector (abraçadeira ou cola quente) para o puxão não arrancar a solda.
4. Etiquetar as duas pontas com o nome do módulo (por exemplo, "SETA ESQ", "FAROL").
5. Testar com multímetro: continuidade em cada fio e **nenhum curto** entre 5 V e GND antes de ligar.

## Para a próxima etapa

1. Medir o passo e o tamanho do conector e anotar aqui o tipo exato.
2. Escolher o conector de 4 vias (I2C) e o de potência (tração, direção).
3. Incluir as pegadas dos conectores na placa de circuito (`hardware/placa/`).
4. Desenhar os suportes e passagens de cabo nas peças 3D.
5. Atualizar os esquemas de montagem com os conectores e as cores.

## Licença

CC BY-SA 4.0, como o resto de `hardware/`.
