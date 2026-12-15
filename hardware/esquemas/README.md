# Esquemas

| Arquivo | O que mostra |
|---|---|
| `montagem_1_alimentacao.*` | Folha 1: bateria, fusíveis, botão, LM2596, pontes e potência |
| `montagem_2_sinais.*` | Folha 2: sinais da ESP32 para cada módulo |
| `pcb_1_esquema.*`, `pcb_2_lista.*` | Esquema e lista de ligações da placa de circuito |
| `1_alimentacao.png`, `2_sinais.png` | Versão antiga dos esquemas (antes da direção por passo) |

Os SVG e PNG são gerados por `gera_montagem.py`, `gera_pcb.py` e `gera_esquema.py`. Edite os scripts, não as imagens. A versão atual dos esquemas é a `montagem_*`.

**Aviso:** a ordem dos 4 bornes da ponte IBT-2 e o tipo de saída do encoder ainda precisam de confirmação com multímetro antes de ligar.
