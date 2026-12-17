# Hardware

Tudo sobre o corpo do mini baja: esquemas, placa, lista de materiais, gabaritos, peças impressas em 3D e fotos. Licença CC BY-SA 4.0.

| Pasta ou arquivo | O que tem |
|---|---|
| [modulos-plug-and-play.md](modulos-plug-and-play.md) | Portas, conector de 4 vias, identificação e proteções das luzes |
| [pinagem.md](pinagem.md) | Qual fio vai em qual pino da ESP32 |
| [lista-de-materiais.md](lista-de-materiais.md) | Tudo o que compõe o carro, com estado de cada item |
| [modulos-de-luz.md](modulos-de-luz.md) | Definição dos módulos WS2812 (anéis de 16 e 12, barra de 8) para sinaleiras e farol |
| [conectores.md](conectores.md) | Conectores de 3 vias para modularizar os módulos, com convenção de cores e pinos |
| [esquemas/](esquemas/) | Esquemas de montagem (alimentação e sinais) e de placa, em PNG e SVG, mais os scripts que os geram |
| [placa/](placa/) | Placa de circuito (projeto em tscircuit e exportação KiCad), em andamento |
| [gabaritos/](gabaritos/) | Gabaritos impressos em escala 1 para 1 (furos da placa ESP32 T7) |
| [caixas-3d/](caixas-3d/) | Peças impressas em 3D: base e tampa, faróis, piscas, carenagem, sensor, direção, aerofólio. Em cada uma, o script que gera o STL |
| [fotos/](fotos/) | Fotos do carro e de referência |

## Regras desta pasta

- Todo arquivo exportado (STL, PNG, PDF) fica **junto do arquivo que o gera** (script Python, projeto).
- Medidas: anote o que foi **medido** e o que foi **estimado**. Peças com dimensões estimadas vêm com "imprimir gabarito antes".
- Peças marcam o estado: *não impresso*, *impresso e testado*, *reprovado*.
- Não envie arquivos de CAD proprietário sem uma exportação aberta (STEP).

## Estado do hardware (dezembro de 2026)

| Parte | Estado |
|---|---|
| Tração, piscas, farol, buzzer, sensor | Funcionando no carro |
| Luz de ré, barras de pisca, INA219 | Montados no desenho e no código, testados só em simulação |
| Direção | Duas opções. Plano atual: motor DC Escap com TB6612 e encoder. Plano B: passo NEMA23 com WD-2404. Sem calibração |
| Aerofólio DRS | Peças desenhadas, sem código |
| Placa de circuito | Medidas da T7 e do conector ainda faltam para fechar |

## Origem dos arquivos

Esta pasta nasceu de uma cópia das pastas de trabalho do mini baja (dezembro de 2026), e os arquivos originais podem ter avançado depois disso. Quem alterar uma peça aqui deve avisar nas *issues*.
