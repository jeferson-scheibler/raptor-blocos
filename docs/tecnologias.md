# Levantamento de tecnologias

Este documento reúne as tecnologias que sustentam o programa, o carro e a distribuição, com a situação de cada uma e o que ainda precisa ser decidido. Complementa a [arquitetura](arquitetura.md), que já compara os cascos de aplicativo, as formas de ligação com o carro e o simulador.

Consulta feita em dezembro de 2026. Versões e situações de projeto mudam, e por isso cada escolha abaixo deve ser conferida num protótipo antes de virar decisão (tarefa T-052).

## Como ler

- **Escolhida:** já consta na arquitetura e tem decisão registrada como proposta.
- **Candidata:** é a melhor opção até agora, mas falta testar.
- **Em aberto:** há mais de uma opção razoável e a escolha depende de teste ou de uma preferência da equipe.
- **A confirmar:** a informação não foi encontrada nas fontes consultadas.

## Resumo

| Camada | Escolha ou candidata | Situação |
|---|---|---|
| Casco do aplicativo | Tauri 2 | Escolhida |
| Linguagem | TypeScript, com Vite | Escolhida |
| Editor de blocos | Blockly 13 | Escolhida |
| Interface ao redor do editor | Svelte ou TypeScript puro | Em aberto |
| Testes unitários | Vitest | Candidata |
| Testes do aplicativo inteiro | WebdriverIO com `@wdio/tauri-service` | Candidata |
| Simulador | Canvas 2D, sem biblioteca | Candidata |
| USB serial | Crate `serialport` em Rust, ou plugin `tauri-plugin-serialplugin` | Em aberto |
| WebSocket no carro | `ESP32Async/ESPAsyncWebServer` 3.x | Candidata |
| Instaladores | NSIS no Windows, AppImage e `.deb` no Linux | Candidata |

## 1. Casco e linguagem

A comparação entre Tauri, Electron, página web, Python com Qt e Flutter está na seção 1 da [arquitetura](arquitetura.md). A escolha foi Tauri 2 com TypeScript e Vite, porque o instalador é pequeno e toda a lógica fica em pacotes TypeScript independentes do casco.

Pendências:

- Abrir um projeto Tauri 2 no Windows e no Linux do laboratório e confirmar que a janela, a rede e o WebSocket funcionam.
- Anotar a versão do Rust, do Node e do pnpm usada, para o ambiente ser igual em todas as máquinas.

## 2. Editor de blocos

O Blockly é mantido atualmente pela Raspberry Pi Foundation, que o recebeu do Google em novembro de 2025. A versão 13 já foi lançada, com navegação por teclado e leitura por leitor de tela ativadas por padrão, o que ajuda na acessibilidade exigida nos [requisitos do ensino médio](requisitos-ensino-medio.md). A documentação avisa que a versão 13 traz mudanças incompatíveis para quem personaliza muito o editor, e o nosso caso é esse.

| Aspecto | O que se sabe |
|---|---|
| Licença | Apache 2.0 (a confirmar no repositório antes de registrar em `terceiros.md`) |
| Blocos próprios | Definidos em JSON, com um gerador de código por bloco |
| Salvar e carregar | O Blockly tem serialização em JSON do espaço de trabalho |
| Acessibilidade | Teclado e leitor de tela por padrão desde a versão 13 |
| Risco | Mudanças incompatíveis entre versões principais. Fixar a versão exata no `package.json` |

Alternativas que não foram pesquisadas a fundo: o `scratch-blocks`, derivado do Blockly e voltado ao estilo do Scratch, e o MakeCode, da Microsoft, que é um produto completo e não uma biblioteca. Nenhum dos dois foi considerado melhor para este caso, mas a comparação formal é uma pendência.

Pendências:

- Criar três blocos próprios (andar, virar, esperar) e gerar a árvore de instruções no formato do núcleo.
- Conferir se o tema do Blockly aceita as cores e os cantos da [identidade visual](identidade-visual.md) sem trabalho excessivo.
- Testar o modo de navegação por teclado com os blocos próprios.

## 3. Interface ao redor do editor

O Blockly desenha o espaço de blocos. O restante (barra superior, botão PARAR, painel do simulador, assistente de conexão, tela de erros) é interface comum e pode ser escrita de três modos.

| Opção | Prós | Contras |
|---|---|---|
| TypeScript puro | Nenhuma dependência, aprendizado mínimo | Código de tela repetitivo e mais difícil de manter conforme cresce |
| Svelte | Pouco código, compilador leve, bom par com Vite e Tauri | Menos conhecido entre os estudantes |
| React | O mais conhecido, muita documentação | Mais pesado e com mais cerimônia para uma interface pequena |

A candidata é o Svelte, pelo tamanho da interface. Como o Blockly é imperativo e fica dentro de um único elemento, qualquer opção convive bem com ele. A decisão depende de a equipe se sentir à vontade, e por isso fica em aberto até o protótipo.

## 4. Testes

| Tipo | Ferramenta | Observação |
|---|---|---|
| Unitários (núcleo, protocolo, simulador) | Vitest | Roda em Node, sem o Tauri. É o que mais vai importar |
| Interface no navegador | Playwright contra o servidor do Vite | Serve porque o mesmo código roda no navegador. Não foi testado no projeto |
| Aplicativo empacotado | WebdriverIO com `@wdio/tauri-service` | Funciona no Windows e no Linux. No macOS exige o provedor embutido do serviço ou uma chave da CrabNebula |
| Firmware | Carro falso em Node e testes de contrato do protocolo | Dispensa a placa nos testes automáticos |

No Linux é preciso instalar o `WebKitWebDriver`, e o `Xvfb` ajuda a rodar sem tela na integração contínua. No Windows o driver do Edge é gerenciado pelo próprio serviço.

Pendência: decidir se o teste do aplicativo empacotado entra já no M1 ou só depois do primeiro instalador. A sugestão é começar apenas com Vitest e com os testes no navegador, e acrescentar o WebdriverIO no M3.

## 5. Simulador

O simulador precisa desenhar uma pista vista de cima, o carro, as luzes e um raio de sensor, com cerca de 30 quadros por segundo.

| Opção | Prós | Contras |
|---|---|---|
| Canvas 2D | Nativo, sem dependência, suficiente para formas simples | Desenhar tudo à mão |
| SVG | Fácil de estilizar e de testar | Fica lento com muitos elementos |
| PixiJS | Rápido e com recursos prontos | Dependência grande para uma pista simples |

A candidata é o Canvas 2D. A física fica no pacote `simulador`, separada do desenho, de modo que trocar a forma de desenhar não afeta os testes.

## 6. USB serial (plano B)

A ligação por USB é o plano B e serve também para atualizar o firmware, depois do MVP. No Tauri há duas saídas.

| Opção | Prós | Contras |
|---|---|---|
| Plugin `tauri-plugin-serialplugin` | Pronto, com interface em JavaScript, ativamente atualizado | As versões variam entre as fontes, e a documentação indica falha de compilação na 3.0.2. É preciso fixar uma versão que compile em cada sistema |
| Crate `serialport` com comandos próprios em Rust | Pequeno e sob nosso controle | Mais código em Rust, que a equipe pretende evitar |

Como o USB não está no MVP, a decisão pode esperar. O protocolo já foi pensado para rodar sobre qualquer canal, e o pacote `protocolo` não deve saber qual canal está em uso.

## 7. WebSocket no firmware

O firmware atual (`firmware/mini_baja_v0/`) usa a biblioteca `WebServer`, que é síncrona e só atende HTTP. O protocolo exige WebSocket, e esta é a escolha que mais pesa antes do M2.

| Opção | Situação |
|---|---|
| `ESP32Async/ESPAsyncWebServer` 3.x | Mantida pela organização ESP32Async, compatível com o Arduino 3 e com o ESP-IDF 5. Tem WebSocket embutido, no mesmo servidor do HTTP |
| `arduinoWebSockets` (Links2004) | A confirmar. Não foram encontradas informações sobre compatibilidade com o Arduino 3 |
| Servidor HTTP do ESP-IDF (`esp_http_server`) | Tem suporte a WebSocket, mas exige sair do ambiente Arduino. A confirmar |

Pontos de atenção:

- **Núcleo do processador.** A biblioteca assíncrona recomenda fixar a tarefa de rede em um só núcleo (`CONFIG_ASYNC_TCP_RUNNING_CORE`) e reduzir a pilha. O laço de controle do carro precisa continuar previsível, então isso deve ser testado com tração, sensor e luzes funcionando juntos.
- **Porta.** O protocolo atual prevê o WebSocket na porta 81, e a biblioteca assíncrona atende a rota `/ws` na mesma porta do HTTP. Basta alterar o protocolo para a porta 80, ou manter a 81 com uma biblioteca de servidor próprio. A escolha deve ser registrada junto com a decisão 0005.
- **Versões incompatíveis.** A biblioteca antiga (`me-no-dev`) não funciona bem com o Arduino 3. É preciso fixar a versão da placa e da biblioteca no `platformio.ini` ou na documentação do firmware.

Pendência: fazer um programa mínimo na ESP32 com WebSocket e `/ws` respondendo `oi` e `ola`, medindo a latência e a estabilidade com a tração ligada.

## 8. Distribuição

O instalador do Tauri gera vários formatos.

| Sistema | Formatos | Observação |
|---|---|---|
| Windows | NSIS (`.exe`) e MSI | NSIS é o mais comum para download direto. O MSI interessa se a universidade quiser instalar pela rede |
| Linux | AppImage, `.deb` e `.rpm` | O AppImage dispensa instalação e serve para os computadores do laboratório |
| macOS | `.dmg` | Fora do MVP |

Assinatura:

- No Windows, a assinatura é feita por padrão apenas em máquinas Windows. Em outros sistemas é preciso configurar um comando próprio de assinatura.
- O comportamento do SmartScreen com instaladores sem assinatura não foi verificado nas fontes consultadas (a confirmar). Como as oficinas usam computadores já instalados, o problema afeta mais quem baixa o app em casa.
- O Tauri não gera MSIX diretamente.

Pendência: decidir se o primeiro instalador sai sem assinatura, com um aviso na página de download, e ver com o DATI se há como obter um certificado.

## 9. Integração contínua

A [arquitetura](arquitetura.md) prevê compilar e testar nos três sistemas desde o M1. A ferramenta é o GitHub Actions, com Windows, Ubuntu e macOS. O Ubuntu precisa dos pacotes do WebKitGTK instalados na máquina de teste.

## O que falta decidir

| Pergunta | Quando | Quem decide |
|---|---|---|
| O Tauri funciona nas máquinas do laboratório? | Antes do M1 | Protótipo |
| Svelte ou TypeScript puro? | No protótipo | Equipe |
| O WebSocket fica na porta 80 ou na 81? | Antes do M2 | Decisão 0005 |
| Qual biblioteca de WebSocket entra no firmware? | Antes do M2 | Programa de teste na ESP32 |
| Plugin ou código próprio para USB? | Depois do MVP | Equipe |
| Instalador assinado ou não? | Antes do M6 | DATI e coordenação |

## Fontes

- [Blockly 13.0.0, anúncio](https://groups.google.com/g/blockly-announce/c/U9-gdZN5NvM)
- [Repositório do Blockly na Raspberry Pi Foundation](https://github.com/RaspberryPiFoundation/blockly)
- [tauri-plugin-serialplugin, documentação](https://docs.rs/crate/tauri-plugin-serialplugin/latest)
- [ESPAsyncWebServer da organização ESP32Async, no registro de componentes da Espressif](https://components.espressif.com/components/esp32async/espasyncwebserver/versions/3.12.1/readme?language=en)
- [Tauri: testes com WebDriver](https://v2.tauri.app/develop/tests/webdriver/)
- [WebdriverIO: suporte a plataformas do serviço Tauri](https://webdriver.io/docs/desktop-testing/tauri/platform-support)
- [Tauri: formatos de pacote do bundler](https://docs.rs/crate/tauri-bundler/2.9.2/source/src/bundle.rs)
