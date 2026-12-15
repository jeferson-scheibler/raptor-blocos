# 0006 Simulador dentro do app, falando o mesmo protocolo

- Estado: Proposta
- Data: 2026-12-15

## Contexto

Em oficinas e no desenvolvimento nem sempre haverá um carro por perto. Queremos também testar sem hardware na integração contínua.

## Decisão

O simulador é um "transporte" do app e fala as mesmas mensagens que o carro. Há também um carro falso, em Node, executado por linha de comando para testes de conexão. A física inicial é simples (modelo cinemático), com sensor de distância por raio.

## Consequências

- Comportamento diferente entre simulador e carro vira um defeito a ser corrigido (um dos dois está errado).
- O simulador pode virar atração própria nas oficinas e no evento.
