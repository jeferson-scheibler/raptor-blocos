# Como contribuir

Obrigado por querer ajudar. Se algo aqui estiver confuso, abra uma *issue* contando onde travou: isso também ajuda.

## Como ajudar

| Área | Exemplos | Quem costuma ajudar |
|---|---|---|
| App e blocos | Telas, blocos novos, interpretador | Eng. de Software |
| Simulador | Física simples do carro, testes | Eng. de Software |
| Protocolo | Mensagens, versões, testes de compatibilidade | Software e Computação |
| Firmware | ESP32, sensores, segurança | Eng. da Computação |
| Hardware | Esquemas, placa, lista de materiais, peças 3D | Eng. da Computação e Mecânica |
| Documentação | Guias, correção de texto | Qualquer curso |
| Oficinas | Roteiros, atividades, teste com estudantes | Qualquer curso |
| Testes | Usar, tentar quebrar, relatar | Qualquer pessoa |

## Primeira contribuição

1. Escolha uma *issue* com o rótulo `primeira-contribuicao` (lista no [roteiro](docs/roteiro/README.md)).
2. Comente que vai assumir a tarefa, para que ninguém repita o trabalho.
3. Crie um *fork* ou um ramo (*branch*) chamado `tipo/assunto-curto`, por exemplo `docs/guia-de-montagem`.
4. Faça a mudança, teste e escreva o *commit* conforme abaixo.
5. Abra um *pull request* com o modelo preenchido. Alguém responde em até 7 dias.

## Ramos e revisão

- Ninguém grava direto na `main`.
- Todo *pull request* precisa de uma aprovação de outra pessoa.
- Mudanças em `firmware/` e no protocolo precisam da aprovação de quem conhece o carro (veja os papéis em [docs/plano-de-trabalho.md](docs/plano-de-trabalho.md)).
- Pull requests pequenos são revisados mais rápido.

## Commits

Em português, no presente, curtos, no formato `tipo(area): o que mudou`.

Tipos: `feat`, `fix`, `docs`, `hw`, `fw`, `test`, `refactor`, `chore`.
Áreas: `app`, `blocos`, `nucleo`, `simulador`, `protocolo`, `firmware`, `hardware`, `docs`.

```
feat(blocos): adiciona bloco de seta para a esquerda
fix(firmware): para o carro quando o Wi-Fi cai
docs(guias): explica como trocar a senha do carro
hw(caixas-3d): ajusta furo do buzzer na base
```

## Regras de qualidade

- **Código:** siga o `.editorconfig` e inclua teste para todo comportamento novo. Os textos da interface ficam no arquivo de textos, para facilitar a tradução.
- **Segurança:** nenhuma mudança pode remover a parada de emergência, o limite de tempo sem sinal ou o bloqueio do sensor. Se mexer nisso, explique no *pull request*.
- **Interface:** siga [docs/identidade-visual.md](docs/identidade-visual.md) e [docs/requisitos-ensino-medio.md](docs/requisitos-ensino-medio.md).
- **Hardware:** diga o que foi medido e o que é estimado, e marque "não testado" quando for o caso. Envie o arquivo editável (script, projeto) junto com o exportado (STL, PDF, PNG).
- **Segredos:** não envie senhas, chaves nem dados pessoais. A senha do Wi-Fi fica em `segredos.h`, que o `.gitignore` já ignora.
- **Textos:** português claro e frases curtas. Termos técnicos novos entram no [glossário](docs/glossario.md).

## Decisões grandes

Mudanças de arquitetura, de protocolo ou de segurança viram uma decisão registrada em `docs/decisoes/`, a partir de `0000-modelo.md`. Abra uma *issue* com o rótulo `decisao`, discuta e só depois implemente.

## Comunicação

- Conversas longas ficam na *issue* ou na aba Discussions.
- As reuniões abertas do DATI têm data, pauta e ata curta em `docs/reunioes/`.
- O que importa para o projeto deve ficar escrito na *issue*, não só em mensagem privada.

## Reconhecimento

Quem contribui entra em `CONTRIBUIDORES.md`, inclusive por teste, desenho e texto.
