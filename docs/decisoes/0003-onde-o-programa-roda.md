# 0003 O programa roda no computador

- Estado: Proposta
- Data: 2026-12-15

## Contexto

Os blocos precisam virar ações do carro. O programa pode ser executado pelo app (computador) ou enviado ao ESP32 para rodar lá.

## Opções

| Opção | Prós | Contras |
|---|---|---|
| Executar no computador | Simples, depura fácil, destaca o bloco em execução, firmware pequeno | Precisa de Wi-Fi durante a execução |
| Executar no carro | Autônomo | Interpretador no ESP32, atualização e depuração mais difíceis |

## Decisão

No MVP, o programa roda no computador, e o carro recebe o estado desejado a cada 100 ms, parando sozinho quando fica sem sinal. O modo autônomo (programa enviado ao carro) fica para depois do MVP e reutilizará a árvore de instruções.

## Consequências

O formato do programa precisa ser simples e estável desde o início. O núcleo precisa ter um relógio previsível e testes de tempo.
