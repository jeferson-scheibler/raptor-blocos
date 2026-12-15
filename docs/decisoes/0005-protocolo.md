# 0005 Protocolo JSON de comandos de estado, versionado

- Estado: Proposta
- Data: 2026-12-15

## Contexto

O app e o carro precisam falar uma língua comum, que seja fácil de implementar, de depurar e de evoluir por mais de uma pessoa.

## Opções

| Opção | Prós | Contras |
|---|---|---|
| JSON de comandos de estado | Legível, simples, tolerante a perda de mensagem | Um pouco maior que binário |
| JSON de eventos ("ande 2 s") | Programa mais parecido com a fala | Perda de mensagem deixa o carro em estado errado, difícil parar |
| Binário próprio | Compacto | Difícil de depurar, estudantes não conseguem ler |
| MQTT ou outro padrão | Padrão de mercado | Exige servidor, complexidade desnecessária |

## Decisão

JSON de comandos de estado, com versão no aperto de mão, sinal de vida a 10 Hz, parada por falta de sinal em 500 ms e mensagem `parar` aceita sempre. Detalhes em `software/protocolo/PROTOCOLO.md`.

## Consequências

Qualquer mudança no protocolo precisa de atualização do documento, dos exemplos e dos testes de compatibilidade, e de uma aprovação de quem cuida do firmware.
