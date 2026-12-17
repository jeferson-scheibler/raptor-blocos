# Lista de materiais

Reúne o que se sabe do mini baja. **Quantidades, valores e links precisam ser conferidos** (tarefa T-012). Os estados são: **ok** (funcionando no carro), **sim.** (testado apenas em simulação) e **plano** (ainda não montado ou sem calibração).

## Eletrônica

| Item | Qtd. | Detalhe | Estado |
|---|---|---|---|
| ESP32 TTGO T7 V1.3 | 1 | Controlador. Wi-Fi e Bluetooth | ok |
| Ponte H de tração BTS7960 (HW-039 ou IBT-2) | 1 | Tração, 12 V | ok |
| Módulos D4184 | 4 | 2 setas, 1 farol, 1 luz de ré | ok (luz de ré: sim.) |
| Sensor VL53L3CX | 1 | Distância à frente, I2C | ok |
| Buzzer 3 a 30 V | 1 | Com transistor BC547 | ok |
| INA219 | 1 | Mede bateria. Em série no ramal do LM2596 | sim. |
| Regulador LM2596 (HW-411) | 1 | 12 V para 5 V | ok |
| Barras WS2812 (CJMCU, 8 LEDs) | 2 | Pisca traseiro. Resistor de 330 ohm no sinal, capacitor de 1000 uF no 5 V | sim. |
| Kit de cabos com conector de 3 vias (vermelho, preto, branco) | a definir | Modularizar os módulos de luz. Ver [conectores.md](conectores.md). Tipo exato a confirmar (JST XH ou PH) | plano |
| Painel de 4 matrizes 8x8 com MAX7219 | 1 | Ré, freio e mensagens na traseira (proposto). Ver [modulos-plug-and-play.md](modulos-plug-and-play.md) | plano |
| Anel WS2812 de 16 LEDs | 1 | Farol principal (proposto). Ver [modulos-de-luz.md](modulos-de-luz.md) | plano |
| Anel WS2812 de 12 LEDs | 1 | Farol auxiliar ou posição (proposto) | plano |
| Driver WD-2404 | 1 | Direção, opção passo | plano |
| Motor de passo NEMA23 SM1.8-D12-CS | 1 | Direção, opção passo | plano |
| Ponte TB6612FNG | 1 | Direção, opção Escap | plano |
| Motor DC Escap/Portescap 28L28-416E | 1 | Direção, opção Escap. 24 V nominal | plano |
| Encoder Koyo TRDA-SH2048B8 | 1 | Direção, opção Escap. 10,8 a 26,4 V | plano |
| Servo MG90S | 1 | Aerofólio DRS | plano |
| Bateria de chumbo 12 V | 1 | Tipo comum ou AGM ainda não confirmado | ok |
| Porta-fusíveis de painel | 2 | 2 A e 1 A | ok |
| Fusível principal | 1 | Perto da bateria, fora do carro | ok |
| Botão de tecla | 1 | Liga só o ramal do LM2596, nunca a tração | ok |
| Resistor 15 a 22 ohm, 5 W | 1 | Luz de ré em 5 V | sim. |
| Faróis de LED de moto | 2 | 0,102 A cada em 12 V | ok |

## Peças impressas em 3D

Impressora Bambu Lab A1, com PLA e, nas lentes, PLA transparente. Arquivos em [caixas-3d/](caixas-3d/).

| Peça | Arquivo | Estado |
|---|---|---|
| Base e tampa do case | `base.stl`, `tampa.stl` | impresso |
| Bandeja da ponte H | `bandeja_ponte_h.stl` | a conferir |
| Placa do botão | `placa_botao.stl` | a conferir |
| Carenagem da frente | `carenagem_esquerda.stl`, `carenagem_direita.stl` | impresso, curva funcionou |
| Faróis (aros, garfos, braçadeiras) | `farol_*.stl` | não impresso |
| Pisca dianteiro (carcaça, tampa, lente, máscara) | `fita_*.stl` | reforço feito, não reimpresso |
| Case do sensor | `sensor_*.stl` | não impresso |
| Direção (terminais, cubo, olhais) | `direcao_*.stl`, `motor_*.stl` | em teste |
| Aerofólio DRS | `aerofolio_*.stl` | não impresso |

## Mecânica e fixação

| Item | Observação |
|---|---|
| Parafusos M2 x 10 | Piscas, sensor, aerofólio |
| Parafusos M3 x 12 | Garfo e braçadeira dos faróis, presilhas |
| Parafuso M4 x 16 | Giro lateral do farol |
| Barra roscada M4 | Barras da direção |
| Terminais rotulares M4 (metal) | Lado do motor |
| Abraçadeiras de nylon | Nos rasgos da carenagem |
| Tubos de 6,5 mm | Estrutura do baja. Medidas em `hardware/caixas-3d/` |

## Ferramentas

Multímetro, ferro de solda, impressora 3D, chaves e alicates, fita isolante e termo-retrátil.
