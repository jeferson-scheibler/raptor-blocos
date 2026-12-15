# 0002 Tauri 2, TypeScript e Blockly

- Estado: Proposta
- Data: 2026-12-15

## Contexto

Precisamos de um app desktop com editor de blocos, que rode em Windows e Linux, com instalador pequeno e com um código que estudantes de software consigam manter.

## Opções

| Opção | Prós | Contras |
|---|---|---|
| Tauri 2 + TypeScript + Blockly | Instalador pequeno, pouca memória, lógica em TypeScript, mesmo código no navegador | Rust para compilar o casco, diferenças entre motores web do sistema |
| Electron + TypeScript + Blockly | Motor único, muita documentação | Instalador e memória grandes |
| PWA (só web) | Sem instalar | Limites do navegador para falar com o carro e USB |
| Python + Qt | Linguagem conhecida | Sem bom editor de blocos, distribuição mais difícil |
| Flutter | Código único para celular | Sem editor de blocos pronto |

## Decisão

Tauri 2 com TypeScript, Vite e Blockly. Toda a lógica fica em pacotes TypeScript independentes do casco (`software/nucleo`, `software/protocolo`, `software/simulador`, `software/blocos`).

## Consequências

- Trocar de casco (para Electron, por exemplo) é viável sem refazer o projeto.
- A integração contínua precisa compilar nos três sistemas desde o início.
- Um tutorial de "como montar o ambiente" é obrigatório em `software/README.md`.
- Gatilho de revisão: se no marco M1 o app tiver problema grave no Linux que não se resolva em duas semanas, reavaliar Electron.
