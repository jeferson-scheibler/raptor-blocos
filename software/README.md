# Software

Tudo o que roda no computador: app de blocos, interpretador, simulador e protocolo.

Estado: **só planejado**. As pastas abaixo têm um `README.md` dizendo o que vão conter.

| Pasta | O que é | Linguagem |
|---|---|---|
| [protocolo/](protocolo/) | Especificação das mensagens entre app e carro, esquemas e exemplos | Texto e JSON |
| [nucleo/](nucleo/) | Interpretador do programa, relógio e regras de segurança | TypeScript |
| [simulador/](simulador/) | Carro virtual e carro falso para testes | TypeScript |
| [blocos/](blocos/) | Blocos, caixa de ferramentas, ícones e textos | TypeScript |
| [app/](app/) | Janela do app (Tauri), telas, instalador | TypeScript e um pouco de Rust |

## Como as pastas se relacionam

```
app  ->  blocos  ->  nucleo  ->  protocolo
                        |
                        +------>  simulador  (implementa o mesmo protocolo)
```

Regra de ouro: `nucleo`, `protocolo` e `simulador` **não** conhecem o Tauri nem o Blockly. Assim é possível testá-los isoladamente e trocar a janela, se for preciso.

## Ambiente de desenvolvimento (quando o código existir)

- Node.js 22 ou mais novo e `pnpm`.
- Rust estável (só para compilar o casco do Tauri).
- Linux: pacotes do WebKitGTK exigidos pelo Tauri (veja a página oficial do Tauri 2).

Comandos previstos na raiz de `software/`:

```bash
pnpm install     # instala as dependências
pnpm test        # roda todos os testes
pnpm dev         # abre o app em modo de desenvolvimento
pnpm build       # gera o instalador
```

Se um comando não funcionar quando o código chegar, abra uma *issue*: o objetivo é qualquer pessoa montar o ambiente em até 30 minutos.
