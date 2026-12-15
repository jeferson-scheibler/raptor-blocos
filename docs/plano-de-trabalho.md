# Plano de trabalho

Versão de 15/12/2026. Revise a cada marco.

## Premissas confirmadas

| Item | Valor |
|---|---|
| Evento | SAE Baja Sul, de 13 a 15 de novembro de 2027 |
| Organização | DATI (Diretório Acadêmico de Tecnologia da Informação) |
| Equipe hoje | 1 pessoa (Jeferson), com convite aos colegas pelo DATI depois do primeiro protótipo |
| Licença | MIT (código), CC BY-SA 4.0 (documentação e hardware) |
| Prazo | cerca de 47 semanas a partir de 15/12/2026 |
| Carro | mini baja com ESP32 TTGO T7 V1.3, controlado hoje pelo celular via Wi-Fi |

Como a equipe começa com uma pessoa, o plano tem **duas camadas**: o que é essencial (caminho crítico, feito mesmo sozinho) e o que depende de ganhar colaboradores.

## O que o mini baja já tem pronto

Resumo do que existe e está testado, segundo o histórico do projeto. Detalhes em [hardware/README.md](../hardware/README.md).

| Item | Estado |
|---|---|
| Tração (BTS7960, GPIO 25, 26, 27, bateria 12 V) | Funcionando |
| Piscas esquerdo e direito (D4184, GPIO 18 e 21) | Funcionando |
| Farol de LED, troca de modo por pulso (GPIO 17) | Funcionando |
| Buzzer 12 V com BC547 (GPIO 22), bipe de ré | Funcionando |
| Sensor frontal VL53L3CX (I2C 13 e 14, XSHUT 4) | Funcionando |
| Luz de ré (GPIO 2) e barras WS2812 de pisca (GPIO 5) | Escritas no firmware, testadas só em simulação |
| Medição de bateria (INA219) | Escrita, testada só em simulação |
| Direção (motor de passo + driver WD-2404, ou motor DC Escap + TB6612 e encoder) | Código com chave entre os dois, **ainda sem calibração** |
| Aerofólio com servo (DRS, GPIO 15) | Peças desenhadas, **sem código** |
| Tela de controle pelo celular (HTTP no Wi-Fi do próprio carro) | Funcionando |
| Case 3D, carenagem, faróis, piscas | Desenhados, parte já impressa e testada |
| Placa de circuito (KiCad) | Em andamento, faltam medidas |

Pendências do carro que afetam o app:

- Direção calibrada e confiável (sem ela, os blocos de virar ficam só no simulador).
- Para gravar a ESP é preciso desconectar cabos (pinos de boot nos GPIO 2, 5 e talvez 15). Corrigir no hardware antes das oficinas.
- Firmware com protocolo novo (ver [arquitetura](arquitetura.md)).

## Escopo

### MVP (o que precisa estar pronto no evento)

1. App desktop (Windows e Linux) com editor de blocos em português.
2. Blocos de: tração, direção, setas, pisca-alerta, farol, luz de ré, buzzer, sensor de distância, bateria, esperar, repetir, se/senão, esperar até, e "quando começar".
3. Botão **Play** e botão **PARAR** sempre visíveis, mais a tecla `Espaço`.
4. Conexão com o carro pelo Wi-Fi dele, com assistente de conexão em 3 passos.
5. **Simulador** com o mesmo protocolo, para usar sem o carro.
6. Parada de segurança no carro (sem sinal, sensor, comando de parar).
7. Salvar e abrir programas.
8. 5 exemplos prontos e um guia de oficina de 90 minutos.
9. Instaladores e página de download.

### Para depois (pós-MVP)

- Enviar o programa para o carro rodar sozinho, sem o computador (modo autônomo).
- Bluetooth e USB como alternativas de conexão.
- Blocos próprios do usuário ("Meus blocos") e variáveis avançadas.
- Mostrar o código gerado (texto) e editar em texto.
- Gráfico ao vivo de sensores e bateria, gravação de percurso.
- Aerofólio DRS e fitas de LED correndo como blocos (depende do hardware estar pronto).
- Inglês e Espanhol.
- Aplicativo para celular e tablet.
- Várias pistas e desafios no simulador, modo competição entre turmas.

### Fora do escopo

- Controle de vários carros ao mesmo tempo.
- Pilotagem por vídeo ou câmera.
- Qualquer uso em veículo de tamanho real.

## Marcos e cronograma

Cada marco tem uma data-alvo e um resultado que dá para demonstrar. As datas assumem trabalho em tempo parcial, junto com as aulas. Se o prazo apertar, corta-se escopo, nunca a segurança.

| Marco | Período | Resultado demonstrável |
|---|---|---|
| **M0 Fundação** | 15/12/2026 a 31/01/2027 | Repositório organizado, decisões registradas, protocolo 0.1 escrito, convite do DATI enviado, nome e identidade visual definidos |
| **M1 Primeiro ciclo** | 01/02 a 28/02/2027 | App abre, tem 3 blocos (andar, virar, esperar), manda comandos para um **simulador** simples. Sem carro ainda |
| **M2 Carro conectado** | 01/03 a 31/03/2027 | Firmware novo no ESP32 aceita o protocolo, parada de segurança funcionando. App comanda o carro de verdade (tração e piscas) |
| **M3 MVP de blocos** | 01/04 a 31/05/2027 | Todos os blocos do MVP, salvar/abrir, sensor de distância, 5 exemplos. Direção funcionando no carro |
| **M4 Piloto com estudantes** | 01/06 a 31/07/2027 | Primeira oficina com estudantes (de preferência 8 a 15), relatório de observação, lista de melhorias priorizada |
| **M5 Beta público** | 01/08 a 15/09/2027 | Instaladores, site de download, guia de oficina revisado, segunda oficina. Congelamento de funcionalidades em 15/09 |
| **M6 Estabilização** | 16/09 a 15/10/2027 | Só correções e polimento. Testes de longa duração, carro reserva, kit de demonstração |
| **M7 Ensaio e evento** | 16/10 a 15/11/2027 | Congelamento de código em 25/10. Ensaio geral em 06/11. Apresentação em 13 a 15/11 |

Datas em julho dependem do recesso acadêmico e da agenda das escolas. Combine as oficinas com os professores com pelo menos 6 semanas de antecedência.

### Linha do caminho crítico

`protocolo 0.1` → `simulador` → `app com 3 blocos` → `firmware com protocolo` → `carro conectado` → `direção calibrada` → `MVP` → `piloto`

Qualquer atraso em um desses itens empurra o resto. Os itens fora dessa linha (documentação extra, exemplos, identidade visual) podem ser delegados.

## Papéis

Com uma equipe pequena, uma pessoa pode ter vários papéis. O importante é cada papel ter uma pessoa responsável, mesmo que seja a mesma.

### Coordenação (inicialmente: Jeferson)

- Mantém o roteiro, as prioridades e o plano em dia.
- Revisa e aprova decisões e pull requests de firmware e protocolo.
- Faz a ponte com o DATI, com a organização do evento e com as escolas.

### Engenharia de Software

| Responsabilidade | Exemplos de tarefas |
|---|---|
| App desktop | Janela, menus, salvar e abrir, instalador, atualização |
| Editor de blocos | Blocos, caixa de ferramentas, ícones, textos simples |
| Núcleo (interpretador) | Rodar o programa, tempo, parada segura, tratamento de erros |
| Simulador | Física simples, pista, sensor de distância virtual |
| Qualidade | Testes automáticos, integração contínua, acessibilidade, testes de usabilidade |
| Documentação do usuário | Guias de uso, vídeos curtos, exemplos |

### Engenharia da Computação

| Responsabilidade | Exemplos de tarefas |
|---|---|
| Firmware ESP32 | Servidor do protocolo, parada de segurança, leitura de sensores |
| Protocolo | Especificação, testes de compatibilidade, versionamento |
| Eletrônica | Placa (KiCad), lista de materiais, corrigir pinos de boot, proteção |
| Integração | Testes de bancada, medição de latência, consumo de bateria |
| Hardware aberto | Esquemas, guia de montagem, peças 3D |

### Papéis que qualquer curso pode ter

- **Oficineiros**: dão a oficina, coletam observações.
- **Design e texto**: ícones, cores, textos curtos, revisão de português.
- **Testadores**: usam, tentam quebrar, relatam.

### O DATI como organizador

O **DATI** organiza o projeto e puxa à frente o grupo. A coordenação técnica inicial é do Jeferson, que cuida do roteiro, do firmware e do protocolo, e o DATI cuida da articulação com as pessoas e com a universidade:

- Divulga o projeto e as tarefas para os cursos.
- Empresta espaço e agenda para reuniões e oficinas.
- Ajuda a conseguir equipamento (computadores para a oficina, roteador).
- Pode ser o canal oficial para relatos de segurança e de conduta.

## Riscos

| Risco | Probabilidade | Efeito | O que fazer |
|---|---|---|---|
| Uma pessoa só não entrega tudo | Alta | Alto | Roteiro com tarefas pequenas, convite do DATI em fevereiro, cortar escopo pós-MVP primeiro |
| Direção do carro não fica confiável | Média | Alto | Manter plano B (passo) e decidir o tipo até o fim de março. O app funciona sem direção usando só tração e luzes |
| Falha do Wi-Fi no evento (muitas redes) | Alta | Alto | Roteador próprio com canal fixo, plano B USB, simulador, carro reserva |
| Latência alta ou perda de pacotes | Média | Médio | Comandos de estado (não eventos), parada por falta de sinal, teste de latência em M2 |
| Mudança de data ou formato do evento | Baixa | Alto | Marcos em semanas relativas, confirmar com a organização até julho |
| Segurança com menores (carro em movimento) | Média | Alto | Rodas suspensas no primeiro teste, velocidade limitada em oficina, adultos presentes, regras do SECURITY.md |
| Falta de peças ou quebra do carro | Média | Médio | Lista de materiais atualizada, peças 3D no repositório, carro reserva |
| Dependência de uma tecnologia que muda (Tauri, Blockly) | Baixa | Médio | Lógica em TypeScript simples, desacoplada da janela; decisões registradas |
| Colegas entram e saem do projeto | Alta | Médio | Documentação boa, revisão por pares, tarefas pequenas, atas por escrito |
| Nome ou marca já usados | Baixa | Baixo | Pesquisar antes do lançamento público |
| Pinos de boot atrapalham a gravação | Alta | Médio | Corrigir na placa nova (diodo e resistor) antes de M3 |

## Critérios de pronto

### Para qualquer tarefa

- Faz o que a issue pede, com os critérios marcados.
- Tem teste (ou explicação de por que não).
- Foi revisada por outra pessoa e entrou na `main`.
- A documentação e o `CHANGELOG.md` foram atualizados.
- Não enfraquece nenhuma regra de segurança.

### Para cada marco

| Marco | Pronto quando |
|---|---|
| M0 | Todos os documentos desta pasta revisados; 5 pessoas além do autor conseguem clonar o repositório e entender a estrutura |
| M1 | Montar 3 blocos, apertar Play e ver o carro virtual andar; testes do núcleo passando |
| M2 | Carro real obedece ao app; ao desligar o Wi-Fi o carro para em até 500 ms; latência média abaixo de 100 ms em teste de 10 minutos |
| M3 | Todos os blocos do MVP funcionam no carro **e** no simulador com o mesmo resultado; instalador gerado |
| M4 | Oficina piloto feita, 8 em cada 10 estudantes concluem a atividade básica, relatório publicado |
| M5 | Instaladores de Windows e Linux publicados; guia de oficina revisado após o piloto |
| M6 | 2 horas de uso contínuo sem travar; carro reserva montado; nenhuma issue crítica aberta |
| M7 | Ensaio geral sem falhas; kit de demonstração empacotado; apresentação preparada |

### Para o MVP como um todo

1. Uma pessoa sem experiência faz o programa básico em 15 minutos.
2. A parada de emergência funciona em 100% dos testes (app, tecla, falta de sinal, sensor).
3. O simulador e o carro respondem ao mesmo protocolo.
4. Todo bloco tem texto curto, ícone e exemplo.
5. Qualquer pessoa consegue montar o ambiente de desenvolvimento seguindo o README, em até 30 minutos.

## Ritmo de trabalho sugerido

- Uma reunião aberta por mês (DATI) com pauta e ata curta.
- Uma issue por tarefa, com marco e critérios.
- Revisão de pull request em até 7 dias.
- Demonstração curta no fim de cada marco.
- Um registro de decisão para cada escolha grande.

## O que preciso confirmar com a organização do evento

- Se haverá espaço e tomada para uma pista de demonstração.
- Regras do Wi-Fi no local (muitas redes no mesmo ambiente).
- Se pode apresentar na programação oficial ou só no estande.
