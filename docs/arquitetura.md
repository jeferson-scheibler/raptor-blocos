# Arquitetura

Este documento explica como as partes do Raptor Blocos se encaixam e por que escolhemos cada uma. As decisões formais, com prós e contras, ficam em [decisoes/](decisoes/).

## Visão geral

```
  Estudante
     |
     v
+---------------------------------------------+
| App desktop (Tauri + TypeScript)            |
|                                             |
|  Editor de blocos (Blockly)                 |
|        |  gera                              |
|        v                                    |
|  Programa (JSON, formato nosso)             |
|        |  executa                           |
|        v                                    |
|  Núcleo (interpretador, relógio, segurança) |
|        |  fala pelo                         |
|        v                                    |
|  Transporte (interface única)               |
+---------+----------------------+------------+
          |                      |
          v                      v
   Simulador (no app)     WebSocket pelo Wi-Fi do carro
   mesmo protocolo               |
                                 v
                    +---------------------------+
                    | Carro (ESP32)             |
                    |  servidor do protocolo    |
                    |  camada de segurança      |
                    |  tração, direção, luzes,  |
                    |  buzzer, sensores         |
                    +---------------------------+
```

A ideia central: o **app decide o que fazer**, o **carro decide o que é seguro fazer**. O programa dos blocos roda no computador, que manda ao carro o estado desejado (por exemplo: tração 40%, seta esquerda ligada). O carro aplica esse estado só enquanto estiver recebendo sinal e enquanto o sensor não disser que há obstáculo.

## Decisões em resumo

| Tema | Recomendação | Registro |
|---|---|---|
| Tecnologia do app | Tauri 2 com TypeScript e Blockly, o mesmo código roda também no navegador | [0002](decisoes/0002-tecnologia-do-app.md) |
| Onde o programa roda | No computador (interpretador no app). Envio para o carro fica para depois | [0003](decisoes/0003-onde-o-programa-roda.md) |
| Ligação com o carro | Wi-Fi do próprio carro, WebSocket. USB e Bluetooth depois | [0004](decisoes/0004-ligacao-com-o-carro.md) |
| Protocolo | JSON por mensagens, comandos de estado, versionado | [0005](decisoes/0005-protocolo.md) |
| Simulador | No app, usando o mesmo protocolo | [0006](decisoes/0006-simulador.md) |
| Repositório | Monorepo com `software/`, `firmware/`, `hardware/`, `docs/` | [0001](decisoes/0001-repositorio-unico.md) |

## 1. Tecnologia do app desktop

Critérios: ser simples de aprender para estudantes de software, ter instalador leve, rodar em Windows e Linux (e macOS), ter um bom editor de blocos pronto e poder mostrar o mesmo app em um navegador.

| Opção | Prós | Contras |
|---|---|---|
| **Tauri 2 + TypeScript + Blockly** | Instalador pequeno (poucos MB), consumo baixo de memória, usa o motor de navegador do sistema, lógica toda em TypeScript, parte nativa fina | Precisa de Rust só para compilar o casco; o motor web muda entre sistemas (WebView2 no Windows, WebKitGTK no Linux), com pequenas diferenças |
| Electron + TypeScript + Blockly | Mais conhecido, um único motor (Chromium) em todo sistema, muita documentação | Instalador grande (mais de 100 MB), mais memória, atualizações de segurança constantes |
| Só página web (PWA) | Nada para instalar, roda até em Chromebook | Conexão com o carro fica presa às regras do navegador (página segura falando com Wi-Fi sem HTTPS), sem USB estável em todo navegador, sem controle da janela |
| Python com Qt | Linguagem comum entre estudantes | Editor de blocos pronto é fraco, distribuição de instalador é mais difícil, interface menos bonita |
| Flutter desktop | Um código para celular e computador | Sem editor de blocos pronto, ecossistema menor para este uso |

**Recomendação: Tauri 2 com TypeScript, Vite e Blockly.**

Motivos:

- O Blockly é a biblioteca de blocos mais madura e é a base de ferramentas conhecidas de ensino. Ela é de web, então combina com Tauri e Electron.
- Toda a lógica (blocos, núcleo, protocolo, simulador) fica em pacotes TypeScript **sem dependência do casco**. Se um dia o Tauri causar problema, trocar o casco por Electron é questão de dias, não de refazer o projeto. Isso reduz o risco da escolha.
- Um instalador pequeno ajuda em oficinas onde a internet da escola é lenta.
- O mesmo código roda no navegador para desenvolvimento e para demonstrações rápidas (modo simulador).
- Rust fica restrito a um arquivo pequeno do casco (janela, acesso à rede e, depois, à porta USB). Quem só mexe nos blocos não precisa saber Rust.

**Ponto de atenção:** o WebKitGTK do Linux tem diferenças de renderização. Para isso, a integração contínua deve gerar e testar o app nos três sistemas desde o marco M1, e as telas devem ser simples (sem efeitos pesados).

## 2. Como os blocos viram comandos

Fluxo completo:

1. **Blocos**: o estudante monta no Blockly.
2. **Programa**: o Blockly gera uma árvore de instruções em JSON no **nosso formato** (não gera JavaScript solto). Isso permite validar, salvar, mostrar e rodar no simulador ou no carro do mesmo jeito, sem executar código arbitrário.
3. **Núcleo**: um interpretador pequeno executa as instruções passo a passo, com relógio próprio. Cada bloco muda o **estado desejado** do carro (tração, direção, luzes, buzzer) ou espera algo (tempo, sensor).
4. **Transporte**: a cada 100 ms (10 vezes por segundo), o núcleo manda ao carro o estado desejado completo. Isso também serve como sinal de vida.
5. **Carro**: aplica o estado dentro de limites seguros e responde com o estado real e os sensores.

Exemplo de programa:

```
quando começar
  ligar seta esquerda
  andar para frente a 40% por 2 segundos
  desligar seta esquerda
  parar
```

vira, no núcleo, uma sequência como: `seta_e=on`, `tracao=40` durante 2000 ms, `seta_e=off`, `tracao=0`.

### Por que o programa roda no computador (e não no carro)

| | No computador (recomendado) | No carro (futuro) |
|---|---|---|
| Prós | Fácil de depurar, mostra o bloco em execução, firmware simples, atualizar é só trocar o app | Funciona sem computador, sem depender do Wi-Fi |
| Contras | Depende do Wi-Fi durante a execução | Precisa de interpretador no ESP32, mais difícil de testar e atualizar |

O carro **para sozinho** se o sinal sumir, então depender do Wi-Fi não é um risco de segurança, só de continuidade. O envio do programa para o carro (modo autônomo) está previsto depois do MVP e usará a mesma árvore de instruções.

## 3. Ligação com o carro

| Meio | Prós | Contras | Papel |
|---|---|---|---|
| **Wi-Fi do carro (ESP32 como ponto de acesso)** | Já funciona hoje, sem cadastro nem pareamento, igual em todos os sistemas, boa velocidade | O computador perde a internet enquanto conectado; em eventos há muitas redes e interferência | **Principal** |
| Wi-Fi via roteador do local | Computador mantém a internet, alcance maior | Depende de uma rede que a gente não controla | Opcional depois |
| USB serial (cabo) | Mais confiável, serve também para gravar o firmware, ótimo plano B no evento | Cabo limita o movimento | **Plano B** e atualização de firmware |
| Bluetooth (BLE) | Sem perda de internet | Suporte irregular nos sistemas de computador, pareamento confunde iniciantes, dá menos banda | Fora do MVP |

Plano para a conexão:

- O carro cria a rede `RaptorBaja-XXXX` (parte final única de cada carro) com senha impressa na etiqueta.
- O app tem um assistente de 3 passos: "Ligue o carro", "Conecte o computador à rede do carro", "Pronto". O app detecta o carro sozinho em `192.168.4.1`.
- Só um app controla o carro por vez. Um segundo recebe a mensagem "carro ocupado".

## 4. Protocolo de comunicação

Resumo das regras (a especificação completa está em [software/protocolo/PROTOCOLO.md](../software/protocolo/PROTOCOLO.md)):

- Mensagens em JSON de texto, por **WebSocket** (porta 81 no carro, rota `/ws`). Legível a olho nu, fácil de depurar, fácil de implementar em qualquer linguagem.
- **Comandos de estado**, não de evento: o app diz "como o carro deve estar", não "faça isto uma vez". Se uma mensagem se perder, a seguinte corrige.
- **Sinal de vida**: o app manda o estado a cada 100 ms. Sem mensagem por 500 ms, o carro para.
- **Parar** é uma mensagem curta, aceita sempre, de qualquer origem.
- **Versão** no primeiro aperto de mão. O carro diz o que ele tem (por exemplo: com ou sem direção, com ou sem sensor), e o app esconde os blocos que não servem.
- **Campos desconhecidos são ignorados**, para o app e o firmware evoluírem em ritmos diferentes.
- Mantemos as rotas HTTP atuais (`/comando`, `/pisca`, `/parar`) por compatibilidade com a tela do celular.

Por que não uma opção binária: JSON a 10 mensagens por segundo é leve para um ESP32 e muito mais fácil para estudantes inspecionarem e testarem. Se um dia for preciso, um formato binário entra como nova versão.

## 5. Simulador e modo de teste sem o carro

O simulador é uma parte do app, não um programa à parte, e **fala o mesmo protocolo** que o carro. Assim o mesmo programa de blocos roda nos dois, e os testes automáticos conferem o comportamento sem hardware.

Três formas de uso:

1. **Dentro do app**: botão "Simulador" ao lado do "Carro". Mostra uma pista vista de cima, o carro, as luzes, o sensor de distância (um raio), e o estado da bateria.
2. **Carro falso por linha de comando**: um servidor WebSocket em Node que se comporta como o carro. Serve para testar a conexão e rodar testes na integração contínua.
3. **Gravação e repetição**: salvar o que o programa mandou e reproduzir depois (usado também para achar problemas).

Primeira versão do simulador: modelo cinemático simples (posição, ângulo, velocidade), paredes e caixas como obstáculos, sensor de distância por raio. Física mais realista fica para depois.

## 6. Requisitos para o ensino médio

Resumo (detalhes em [requisitos-ensino-medio.md](requisitos-ensino-medio.md)):

- **Pouca leitura**: ícones grandes com uma ou duas palavras, mensagens de erro de uma linha com um desenho.
- **Interface clara**: poucos blocos por vez, categorias por cor, um modo "iniciante" que mostra só o essencial.
- **Seguro por padrão**: velocidade limitada em modo oficina, carro só anda depois de um "ligar" explícito, parada sempre à vista.
- **Como parar tudo**: botão PARAR sempre visível, tecla `Espaço`, falta de sinal por meio segundo, sensor de obstáculo, e o interruptor físico da bateria.

## 7. Dados do carro e reaproveitamento do que existe

O firmware atual (`firmware/mini_baja_v0/`) já controla todos os módulos pelo celular, com o servidor HTTP no próprio ESP32 e a regra de parada por falta de sinal. A migração é feita em passos:

1. Manter o firmware atual funcionando.
2. Acrescentar o servidor WebSocket que fala o protocolo novo, reaproveitando as funções de tração, luzes, buzzer e sensor.
3. Separar o código em arquivos (hoje é um só de mais de mil linhas) em `firmware/raptor_fw/`.
4. Remover o que for obsoleto só depois que o app novo estiver estável.

A tela do celular continua como alternativa de controle manual, e serve de teste durante o desenvolvimento.

## 8. Qualidade e segurança

- **Testes**: núcleo, protocolo e simulador com testes automáticos (Vitest). Testes de compatibilidade do protocolo com exemplos fixos em `software/protocolo/exemplos/`.
- **Integração contínua**: a cada pull request, rodar testes e compilar o app nos três sistemas.
- **Segurança**: camadas independentes (app, carro, físico). Nenhuma depende de outra para parar o carro.
- **Privacidade**: o app não coleta dados nem usa a internet para funcionar. Nada de contas.
