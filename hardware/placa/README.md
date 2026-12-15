# Placa de circuito

Placa que une a ESP32 T7 em soquete e cinco fichas Phoenix de 3,5 mm para os módulos do carro.

| Arquivo | O que é |
|---|---|
| `placa.circuit.tsx` | Projeto em tscircuit (código que descreve a placa) |
| `placa.kicad_pcb` | Exportação para o KiCad |
| `placa_v2.png` | Imagem da versão 2 |

Estado: **em andamento**. Faltam as medidas da T7 e do conector macho de 2 pinos para fechar a placa, e o código traz comentários indicando o que ainda é estimado. Só mande fabricar depois de imprimir o gabarito em escala 1 para 1 (`hardware/gabaritos/`) e conferir os furos.

Para regerar (precisa de Node.js): `npm install` e o comando do tscircuit descrito no `package.json` da pasta original. Se for continuar este trabalho aqui, adicione o `package.json` e as instruções.
