# 0001 Um repositório único com software, firmware, hardware e docs

- Estado: Proposta
- Data: 2026-12-15

## Contexto

O projeto mistura app, firmware, protocolo, peças 3D e guias. Se cada parte ficar em um repositório, a mesma mudança (por exemplo, um campo novo no protocolo) exigiria três *pull requests* coordenados, e quem chega de fora não saberia por onde começar.

## Opções

| Opção | Prós | Contras |
|---|---|---|
| Um repositório (monorepo) | Mudança atômica entre app, protocolo e firmware; uma só lista de tarefas; fácil de achar tudo | Clone maior por causa dos modelos 3D |
| Um repositório por parte | Cada parte tem seu ritmo | Coordenação difícil, protocolo em dois lugares, muitas *issues* espalhadas |

## Decisão

Um repositório único, com uma pasta por área e um `README.md` em cada uma. Os arquivos grandes de modelos 3D ficam em `hardware/caixas-3d/`; se o total passar de 100 MB, migraremos para o Git LFS.

## Consequências

Os revisores de cada área ficam definidos em `CODEOWNERS` quando houver mais gente. Os rótulos das *issues* indicam a área.
