# Peças impressas em 3D

Cada peça tem um script `gera_*.py` que gera os STL e uma prévia `previa_*.png`. Edite o script, não o STL.

| Script | Gera |
|---|---|
| `gera_case.py` | Base, tampa, bandeja da ponte H, placa do botão, gabaritos |
| `gera_fita.py` | Pisca dianteiro e traseiro (carcaça, tampa, lente, máscara) |
| `gera_sensor.py` | Case do sensor de distância |
| `gera_carenagem.py` | Carenagem da frente, em duas metades |
| `gera_farol.py` | Aros, garfos e braçadeiras do farol |
| `gera_direcao.py`, `gera_motor.py`, `gera_olhal.py` | Terminais, cubo, braço e olhais da direção |
| `gera_aerofolio.py` | Aba, suporte do servo e pé do aerofólio DRS |

## Como gerar

```bash
python3 -m venv .venv
.venv/bin/pip install numpy manifold3d
.venv/bin/python gera_case.py
```

Se um script pedir outra biblioteca, instale e acrescente aqui.

## Impressão

Impressora de referência: Bambu Lab A1, com PLA. Cada script indica a melhor orientação de impressão e se a peça precisa de suporte. Nas peças de encaixe, imprima antes o gabarito.

## Estado das peças

Veja a tabela em [../lista-de-materiais.md](../lista-de-materiais.md).
