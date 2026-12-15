# simulador

Carro virtual que fala o mesmo protocolo do carro real.

## Duas partes

1. **Simulador no app**: pista vista de cima, carro, luzes, sensor de distância por raio e bateria.
2. **Carro falso** (`carro-falso`): servidor WebSocket em Node que imita o carro. Serve para testar a conexão e rodar testes na integração contínua sem hardware.

## Primeira versão (marco M1)

- Modelo cinemático: posição, ângulo e velocidade, com ângulo máximo de direção e aceleração limitada.
- Paredes e caixas como obstáculos, sensor de distância por raio com alcance de 1,2 m.
- Seta e farol visuais, buzzer com som simples.
- Obedece à regra de parada por falta de sinal igual ao carro.

Se o simulador e o carro se comportarem diferente para o mesmo programa, é defeito: abra uma *issue* dizendo qual dos dois está errado.
