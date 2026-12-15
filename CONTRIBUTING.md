# Como contribuir

Que bom ter você aqui! Este guia explica, passo a passo, como ajudar. Se algo estiver confuso, isso já é uma contribuição: abra uma issue contando onde travou.

## Tipos de ajuda

| Área | Exemplos | Quem costuma ajudar |
|---|---|---|
| App e blocos | Telas, blocos novos, interpretador | Eng. de Software |
| Simulador | Física simples do carro, testes | Eng. de Software |
| Protocolo | Mensagens, versões, testes de compatibilidade | Software e Computação |
| Firmware | ESP32, sensores, segurança | Eng. da Computação |
| Hardware | Esquemas, placa, lista de materiais, peças 3D | Eng. da Computação e mecânica |
| Documentação | Guias, tradução, correção de texto | Qualquer curso |
| Oficinas | Roteiros, atividades, teste com estudantes | Qualquer curso |
| Testes | Usar, tentar quebrar, relatar | Qualquer pessoa |

## Primeira contribuição em 5 passos

1. Procure uma issue com o rótulo `primeira-contribuicao` ([roteiro](docs/roteiro/README.md)).
2. Comente na issue dizendo que vai pegar. Assim ninguém faz o mesmo trabalho em dobro.
3. Crie uma cópia do repositório (*fork*) ou um ramo (*branch*) com o nome `tipo/assunto-curto`, por exemplo `docs/guia-de-montagem`.
4. Faça a mudança, teste e escreva a mensagem do commit (veja abaixo).
5. Abra um *pull request* preenchendo o modelo. Alguém da equipe responde em até 7 dias.

## Ramos e revisão

- O ramo `main` está sempre estável. Ninguém grava direto nele.
- Todo pull request precisa de pelo menos uma aprovação de outra pessoa.
- Mudanças em `firmware/` e no protocolo precisam de uma aprovação de quem conhece o carro (veja `docs/plano-de-trabalho.md`, seção de papéis).
- Pull requests pequenos e focados são revisados mais rápido.

## Mensagens de commit

Em português, no presente, curtas, com um tipo no começo:

```
tipo(area): o que mudou
```

Tipos: `feat` (novidade), `fix` (correção), `docs` (documentação), `hw` (hardware), `fw` (firmware), `test`, `refactor`, `chore` (organização).
Áreas: `app`, `blocos`, `nucleo`, `simulador`, `protocolo`, `firmware`, `hardware`, `docs`.

Exemplos:

```
feat(blocos): adiciona bloco de seta para a esquerda
fix(firmware): para o carro quando o Wi-Fi cai
docs(guias): explica como trocar a senha do carro
hw(caixas-3d): ajusta furo do buzzer na base
```

## Regras de qualidade

- **Código**: siga o `.editorconfig`. Todo comportamento novo vem com teste. No app, nada de texto fixo na interface: use o arquivo de textos (para poder traduzir e simplificar a leitura).
- **Segurança**: nenhuma mudança pode remover a parada de emergência, o limite de tempo sem sinal ou o bloqueio do sensor. Se mexer nisso, explique no pull request.
- **Interface**: siga [docs/identidade-visual.md](docs/identidade-visual.md) e [docs/requisitos-ensino-medio.md](docs/requisitos-ensino-medio.md).
- **Hardware**: informe o que foi medido e o que é estimado. Marque "não testado" quando for o caso. Inclua o arquivo editável (script, projeto) junto do arquivo exportado (STL, PDF, PNG).
- **Segredos**: nunca envie senhas, chaves ou dados pessoais. Senhas de Wi-Fi ficam em `segredos.h`, que o `.gitignore` já ignora.
- **Textos**: português claro, frases curtas, sem jargão sem explicação. Se usar um termo técnico, ponha no [glossário](docs/glossario.md).

## Decisões grandes

Mudanças que afetam a arquitetura (trocar tecnologia, mudar o protocolo, mexer na segurança) viram uma **decisão registrada** em `docs/decisoes/`, no modelo `0000-modelo.md`. Abra uma issue com o rótulo `decisao`, discuta, e só depois implemente.

## Reuniões e comunicação

- Discussões longas: na issue ou na aba *Discussions* do repositório.
- Reuniões abertas pelo DATI: data e pauta ficam em `docs/reunioes/` (ata curta, em texto).
- Evite combinar coisas só por mensagem privada: se importa para o projeto, deixe escrito na issue.

## Reconhecimento

Todas as pessoas que contribuem entram em `CONTRIBUIDORES.md`, inclusive quem ajudou com testes, desenho e texto.
