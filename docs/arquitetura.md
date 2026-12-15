# Arquitetura

Como as partes do Raptor Blocos se ligam. As decisões formais, com prós e contras, estão em [decisoes/](decisoes/).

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

O app decide o que fazer, e o carro decide o que é seguro fazer. O programa roda no computador e envia ao carro o estado desejado (por exemplo, tração em 40% e seta esquerda ligada), que o carro só aplica enquanto receber sinal e enquanto o sensor não acusar obstáculo.

## Decisões em resumo

| Tema | Escolha | Registro |
|---|---|---|
| Tecnologia do app | Tauri 2 com TypeScript e Blockly. O mesmo código roda no navegador | [0002](decisoes/0002-tecnologia-do-app.md) |
| Onde o programa roda | No computador, com o interpretador no app. O envio para o carro fica para depois | [0003](decisoes/0003-onde-o-programa-roda.md) |
| Ligação com o carro | Wi-Fi do próprio carro, por WebSocket. USB e Bluetooth depois | [0004](decisoes/0004-ligacao-com-o-carro.md) |
| Protocolo | JSON por mensagens, comandos de estado, versionado | [0005](decisoes/0005-protocolo.md) |
| Simulador | Dentro do app, com o mesmo protocolo | [0006](decisoes/0006-simulador.md) |
| Repositório | Monorepo com `software/`, `firmware/`, `hardware/` e `docs/` | [0001](decisoes/0001-repositorio-unico.md) |

## 1. Tecnologia do app

Critérios: simples de aprender para estudantes de software, instalador leve, Windows e Linux (e macOS), editor de blocos pronto e possibilidade de rodar no navegador.

| Opção | Prós | Contras |
|---|---|---|
| **Tauri 2 + TypeScript + Blockly** | Instalador de poucos MB, pouca memória, usa o motor web do sistema, lógica toda em TypeScript | Precisa de Rust para compilar o casco. O motor web varia (WebView2 no Windows, WebKitGTK no Linux), com pequenas diferenças |
| Electron + TypeScript + Blockly | Mais conhecido, um único motor (Chromium), muita documentação | Instalador acima de 100 MB, mais memória, atualizações de segurança frequentes |
| Só página web (PWA) | Nada para instalar | A conexão com o carro fica sujeita às regras do navegador (página segura falando com Wi-Fi sem HTTPS) e não há USB estável em todos |
| Python com Qt | Linguagem comum entre estudantes | Editor de blocos pronto é fraco, instalador mais difícil, interface menos cuidada |
| Flutter desktop | Um código para celular e computador | Sem editor de blocos pronto, ecossistema menor para este uso |

Escolha: Tauri 2 com TypeScript, Vite e Blockly.

- O Blockly é a biblioteca de blocos mais madura e base de várias ferramentas de ensino. É feita para web, então serve ao Tauri e ao Electron.
- Blocos, núcleo, protocolo e simulador ficam em pacotes TypeScript que não dependem do casco. Se o Tauri der problema, trocá-lo por Electron leva dias.
- O instalador pequeno ajuda em escolas com internet lenta.
- O mesmo código roda no navegador, para desenvolvimento e demonstrações rápidas no simulador.
- O Rust fica restrito a um arquivo pequeno (janela, rede e, depois, porta USB). Quem mexe só nos blocos não precisa saber Rust.

O WebKitGTK do Linux renderiza de forma um pouco diferente. A integração contínua deve compilar e testar o app nos três sistemas desde o M1, e as telas devem evitar efeitos pesados.

## 2. Como os blocos viram comandos

1. O estudante monta os blocos no Blockly.
2. O Blockly gera uma árvore de instruções em JSON, no nosso formato (não gera JavaScript solto). Assim é possível validar, salvar, mostrar e rodar o programa no simulador ou no carro sem executar código arbitrário.
3. O núcleo, um interpretador pequeno com relógio próprio, executa as instruções passo a passo. Cada bloco muda o estado desejado do carro (tração, direção, luzes, buzzer) ou espera algo (tempo, sensor).
4. A cada 100 ms, o núcleo manda ao carro o estado completo. Isso também serve de sinal de vida.
5. O carro aplica o estado dentro de limites seguros e responde com o estado real e os sensores.

Exemplo:

```
quando começar
  ligar seta esquerda
  andar para frente a 40% por 2 segundos
  desligar seta esquerda
  parar
```

No núcleo isso vira `seta_e=on`, `tracao=40` por 2000 ms, `seta_e=off`, `tracao=0`.

### Por que o programa roda no computador

| | No computador (escolhido) | No carro (futuro) |
|---|---|---|
| Prós | Fácil de depurar, mostra o bloco em execução, firmware simples, atualizar é trocar o app | Funciona sem computador e sem Wi-Fi |
| Contras | Depende do Wi-Fi durante a execução | Exige interpretador no ESP32, mais difícil de testar e atualizar |

Como o carro para sozinho quando o sinal some, depender do Wi-Fi afeta a continuidade, não a segurança. O modo autônomo está previsto depois do MVP e usará a mesma árvore de instruções.

## 3. Ligação com o carro

| Meio | Prós | Contras | Papel |
|---|---|---|---|
| **Wi-Fi do carro (ESP32 como ponto de acesso)** | Já funciona, sem cadastro nem pareamento, igual em todos os sistemas, boa velocidade | O computador perde a internet enquanto conectado. Em eventos há muitas redes e interferência | Principal |
| Wi-Fi via roteador do local | O computador mantém a internet e o alcance é maior | Depende de uma rede fora do nosso controle | Opcional, depois |
| USB serial | Mais confiável, serve também para gravar o firmware | O cabo limita o movimento | Plano B e atualização de firmware |
| Bluetooth (BLE) | Não tira o computador da internet | Suporte irregular, pareamento confunde iniciantes, menos banda | Fora do MVP |

A conexão funciona assim:

- O carro cria a rede `RaptorBaja-XXXX` (o final é único por carro), com a senha impressa numa etiqueta.
- O app tem um assistente de 3 passos: ligar o carro, conectar o computador à rede dele e pronto. O app encontra o carro em `192.168.4.1`.
- Só um app controla o carro por vez. O segundo recebe "carro ocupado".

## 4. Protocolo

A especificação completa está em [software/protocolo/PROTOCOLO.md](../software/protocolo/PROTOCOLO.md). As regras principais:

- Mensagens em JSON de texto por WebSocket (porta 81 no carro, rota `/ws`). É legível e fácil de depurar em qualquer linguagem.
- Os comandos descrevem o estado do carro, não eventos. Se uma mensagem se perder, a próxima corrige.
- O app manda o estado a cada 100 ms. Sem mensagem por 500 ms, o carro para.
- A mensagem `parar` é curta e aceita sempre.
- No primeiro contato o carro informa o que tem (com ou sem direção, com ou sem sensor) e o app esconde os blocos que não servem.
- Campos desconhecidos são ignorados, para app e firmware evoluírem em ritmos diferentes.
- As rotas HTTP atuais (`/comando`, `/pisca`, `/parar`) continuam, para a tela do celular.

JSON a 10 mensagens por segundo é leve para o ESP32 e mais fácil de inspecionar. Se algum dia for preciso, um formato binário entra como nova versão.

## 5. Simulador

O simulador faz parte do app e fala o mesmo protocolo que o carro. Assim o mesmo programa roda nos dois e os testes automáticos conferem o comportamento sem hardware. Ele tem três usos:

1. **No app:** o botão "Simulador" fica ao lado do "Carro" e mostra uma pista vista de cima, o carro, as luzes, o sensor de distância (um raio) e a bateria.
2. **Carro falso por linha de comando:** um servidor WebSocket em Node que se comporta como o carro, para testar a conexão e rodar a integração contínua.
3. **Gravação e repetição:** salva o que o programa mandou e reproduz depois, útil para achar problemas.

A primeira versão usa um modelo simples (posição, ângulo, velocidade), com paredes e caixas como obstáculos e sensor por raio. Física mais realista fica para depois.

## 6. Ensino médio

Detalhes em [requisitos-ensino-medio.md](requisitos-ensino-medio.md).

- **Pouca leitura:** ícones grandes com uma ou duas palavras e erros de uma linha com desenho.
- **Interface clara:** poucos blocos por vez, categorias por cor e um modo iniciante só com o essencial.
- **Seguro por padrão:** velocidade limitada em modo oficina, carro só anda depois de um "ligar" explícito, parada sempre à vista.
- **Parada:** botão PARAR, tecla `Espaço`, falta de sinal por meio segundo, sensor de obstáculo e o interruptor da bateria.

## 7. O que já existe

O firmware atual (`firmware/mini_baja_v0/`) controla todos os módulos pelo celular, com servidor HTTP no ESP32 e parada por falta de sinal. A migração segue estes passos:

1. Manter o firmware atual funcionando.
2. Acrescentar o servidor WebSocket com o protocolo novo, reaproveitando as funções de tração, luzes, buzzer e sensor.
3. Dividir o código em arquivos (hoje é um só, com mais de mil linhas) em `firmware/raptor_fw/`.
4. Remover o que ficar obsoleto só depois que o app novo estiver estável.

A tela do celular continua como controle manual e serve de teste durante o desenvolvimento.

## 8. Qualidade e segurança

- **Testes:** núcleo, protocolo e simulador com Vitest. O protocolo tem testes de compatibilidade com exemplos fixos em `software/protocolo/exemplos/`.
- **Integração contínua:** a cada *pull request*, roda os testes e compila o app nos três sistemas.
- **Segurança:** camadas independentes (app, carro, físico). Cada uma para o carro sem depender das outras.
- **Privacidade:** o app não coleta dados, não usa a internet para funcionar e não tem contas.
