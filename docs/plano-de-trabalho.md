# Plano de trabalho

Versão de 15/12/2026, a revisar a cada marco.

## Premissas

| Item | Valor |
|---|---|
| Evento | SAE Baja Sul, de 13 a 15 de novembro de 2027 |
| Organização | DATI (Diretório Acadêmico de Tecnologia da Informação) |
| Equipe hoje | 1 pessoa (Jeferson). Os colegas são convidados pelo DATI depois do primeiro protótipo |
| Licença | MIT (código) e CC BY-SA 4.0 (documentação e hardware) |
| Prazo | cerca de 47 semanas a partir de 15/12/2026 |
| Carro | mini baja com ESP32 TTGO T7 V1.3, controlado hoje pelo celular via Wi-Fi |

Como a equipe começa com uma pessoa, o plano separa o essencial (caminho crítico, que pode ser feito por uma só pessoa) do que depende de novos colaboradores.

## Estado do carro

Segundo o histórico do projeto. Detalhes em [hardware/README.md](../hardware/README.md).

| Item | Estado |
|---|---|
| Tração (BTS7960, GPIO 25, 26, 27, bateria 12 V) | Funcionando |
| Piscas esquerdo e direito (D4184, GPIO 18 e 21) | Funcionando |
| Farol de LED, modo trocado por pulso (GPIO 17) | Funcionando |
| Buzzer 12 V com BC547 (GPIO 22), bipe de ré | Funcionando |
| Sensor frontal VL53L3CX (I2C 13 e 14, XSHUT 4) | Funcionando |
| Luz de ré (GPIO 2) e barras WS2812 de pisca (GPIO 5) | No firmware, testadas só em simulação |
| Medição de bateria (INA219) | No firmware, testada só em simulação |
| Direção (motor de passo com WD-2404, ou motor DC Escap com TB6612 e encoder) | Código com chave entre os dois, sem calibração |
| Aerofólio com servo (DRS, GPIO 15) | Peças desenhadas, sem código |
| Tela de controle pelo celular (HTTP no Wi-Fi do carro) | Funcionando |
| Case 3D, carenagem, faróis, piscas | Desenhados, parte já impressa e testada |
| Placa de circuito (KiCad) | Em andamento, faltam medidas |

Pendências que afetam o app:

- Direção calibrada. Sem ela, os blocos de virar só funcionam no simulador.
- Gravar a ESP exige desconectar cabos, por causa dos pinos de boot (GPIO 2, 5 e talvez 15). Corrigir no hardware antes das oficinas.
- Firmware com o protocolo novo (veja a [arquitetura](arquitetura.md)).

## Escopo

### MVP (pronto até o evento)

1. App desktop para Windows e Linux, com editor de blocos em português.
2. Blocos de tração, direção, setas, pisca-alerta, farol, luz de ré, buzzer, sensor de distância, bateria, esperar, repetir, se/senão, esperar até e "quando começar".
3. Botões Play e PARAR sempre visíveis, e a tecla `Espaço` para parar.
4. Conexão com o Wi-Fi do carro, com assistente de 3 passos.
5. Simulador com o mesmo protocolo, para usar sem o carro.
6. Parada de segurança no carro (sem sinal, sensor, comando de parar).
7. Salvar e abrir programas.
8. 5 exemplos e um guia de oficina de 90 minutos.
9. Instaladores e página de download.

### Depois do MVP

- Enviar o programa para o carro rodar sozinho (modo autônomo).
- USB e Bluetooth como alternativas de conexão.
- Blocos próprios do usuário e variáveis avançadas.
- Mostrar e editar o código gerado.
- Gráfico ao vivo de sensores e bateria, gravação de percurso.
- Aerofólio DRS e fitas de LED como blocos, quando o hardware estiver pronto.
- Inglês e espanhol.
- Aplicativo para celular e tablet.
- Mais pistas e desafios no simulador, com competição entre turmas.

### Fora do escopo

- Controle de vários carros ao mesmo tempo.
- Pilotagem por vídeo ou câmera.
- Uso em veículo de tamanho real.

## Marcos

Cada marco tem uma data-alvo e um resultado demonstrável. As datas supõem trabalho em tempo parcial, junto com as aulas. Se o prazo apertar, reduz-se o escopo, nunca a segurança.

| Marco | Período | Resultado |
|---|---|---|
| M0 Fundação | 15/12/2026 a 31/01/2027 | Repositório organizado, decisões registradas, protocolo 0.1 escrito, convite do DATI enviado, nome e identidade definidos |
| M1 Primeiro ciclo | 01/02 a 28/02/2027 | App abre, tem 3 blocos (andar, virar, esperar) e comanda um simulador simples |
| M2 Carro conectado | 01/03 a 31/03/2027 | Firmware novo aceita o protocolo e a parada de segurança funciona. O app comanda o carro de verdade (tração e piscas) |
| M3 MVP de blocos | 01/04 a 31/05/2027 | Todos os blocos do MVP, salvar e abrir, sensor de distância, 5 exemplos. Direção funcionando no carro |
| M4 Piloto com estudantes | 01/06 a 31/07/2027 | Primeira oficina (de preferência 8 a 15 estudantes), relatório de observação, lista de melhorias |
| M5 Beta público | 01/08 a 15/09/2027 | Instaladores, site de download, guia de oficina revisado, segunda oficina. Funcionalidades congeladas em 15/09 |
| M6 Estabilização | 16/09 a 15/10/2027 | Só correções e polimento. Testes de longa duração, carro reserva, kit de demonstração |
| M7 Ensaio e evento | 16/10 a 15/11/2027 | Código congelado em 25/10, ensaio geral em 06/11, apresentação de 13 a 15/11 |

As datas de julho dependem do recesso acadêmico e da agenda das escolas. Combine as oficinas com os professores com 6 semanas de antecedência.

### Caminho crítico

`protocolo 0.1` → `simulador` → `app com 3 blocos` → `firmware com protocolo` → `carro conectado` → `direção calibrada` → `MVP` → `piloto`

Um atraso em qualquer etapa empurra as seguintes. O que está fora dessa linha (documentação extra, exemplos, identidade visual) pode ser delegado.

## Papéis

Numa equipe pequena, uma pessoa pode ter vários papéis, mas cada papel precisa de alguém responsável.

**Coordenação (por enquanto, Jeferson).** Mantém o roteiro e as prioridades, revisa as decisões e os *pull requests* de firmware e protocolo, e faz a ponte com o DATI, a organização do evento e as escolas.

**Engenharia de Software**

| Responsabilidade | Exemplos |
|---|---|
| App desktop | Janela, menus, salvar e abrir, instalador, atualização |
| Editor de blocos | Blocos, caixa de ferramentas, ícones, textos simples |
| Núcleo (interpretador) | Rodar o programa, tempo, parada segura, erros |
| Simulador | Física simples, pista, sensor de distância virtual |
| Qualidade | Testes automáticos, integração contínua, acessibilidade, testes de usabilidade |
| Documentação do usuário | Guias, vídeos curtos, exemplos |

**Engenharia da Computação**

| Responsabilidade | Exemplos |
|---|---|
| Firmware ESP32 | Servidor do protocolo, parada de segurança, leitura de sensores |
| Protocolo | Especificação, testes de compatibilidade, versionamento |
| Eletrônica | Placa (KiCad), lista de materiais, pinos de boot, proteção |
| Integração | Testes de bancada, latência, consumo de bateria |
| Hardware aberto | Esquemas, guia de montagem, peças 3D |

**Qualquer curso.** Oficineiros (dão a oficina e anotam observações), design e texto (ícones, cores, revisão de português) e testadores (usam, tentam quebrar e relatam).

**DATI.** Organiza o projeto e puxa o grupo. A coordenação técnica inicial é do Jeferson, e o DATI cuida da articulação com as pessoas e a universidade: divulga o projeto e as tarefas para os cursos, cede espaço e agenda para reuniões e oficinas, ajuda a conseguir equipamento (computadores para a oficina, roteador) e pode ser o canal oficial para relatos de segurança e de conduta.

## Riscos

| Risco | Prob. | Efeito | O que fazer |
|---|---|---|---|
| Uma pessoa só não entrega tudo | Alta | Alto | Tarefas pequenas, convite do DATI em fevereiro, cortar o pós-MVP primeiro |
| Direção do carro não fica confiável | Média | Alto | Manter o plano B (passo) e decidir o tipo até o fim de março. O app funciona sem direção, só com tração e luzes |
| Wi-Fi do evento congestionado | Alta | Alto | Roteador próprio em canal fixo, USB como plano B, simulador, carro reserva |
| Latência alta ou perda de pacotes | Média | Médio | Comandos de estado, parada por falta de sinal, teste de latência no M2 |
| Mudança de data ou formato do evento | Baixa | Alto | Marcos em semanas relativas, confirmar com a organização até julho |
| Segurança com menores | Média | Alto | Rodas suspensas no primeiro teste, velocidade limitada em oficina, adultos presentes, regras do SECURITY.md |
| Falta de peças ou quebra do carro | Média | Médio | Lista de materiais atualizada, peças 3D no repositório, carro reserva |
| Tecnologia que muda (Tauri, Blockly) | Baixa | Médio | Lógica em TypeScript simples, separada da janela, decisões registradas |
| Colegas entram e saem | Alta | Médio | Boa documentação, revisão por pares, tarefas pequenas, atas escritas |
| Nome ou marca já usados | Baixa | Baixo | Pesquisar antes do lançamento público |
| Pinos de boot atrapalham a gravação | Alta | Médio | Corrigir na placa nova (diodo e resistor) antes do M3 |

## Critérios de pronto

**Qualquer tarefa**

- Faz o que a *issue* pede, com os critérios marcados.
- Tem teste, ou uma explicação de por que não tem.
- Foi revisada por outra pessoa e entrou na `main`.
- Documentação e `CHANGELOG.md` atualizados.
- Não enfraquece nenhuma regra de segurança.

**Cada marco**

| Marco | Pronto quando |
|---|---|
| M0 | Documentos revisados e 5 pessoas além do autor conseguem clonar o repositório e entender a estrutura |
| M1 | Dá para montar 3 blocos, apertar Play e ver o carro virtual andar, com os testes do núcleo passando |
| M2 | O carro real obedece ao app, para em até 500 ms quando o Wi-Fi cai, e a latência média fica abaixo de 100 ms em 10 minutos de teste |
| M3 | Todos os blocos do MVP funcionam no carro e no simulador com o mesmo resultado, e o instalador é gerado |
| M4 | Oficina piloto feita, 8 em cada 10 estudantes concluem a atividade básica, relatório publicado |
| M5 | Instaladores de Windows e Linux publicados e guia de oficina revisado após o piloto |
| M6 | 2 horas de uso contínuo sem travar, carro reserva montado, nenhuma *issue* crítica aberta |
| M7 | Ensaio geral sem falhas, kit de demonstração empacotado, apresentação preparada |

**MVP**

1. Uma pessoa sem experiência faz o programa básico em 15 minutos.
2. A parada de emergência funciona em todos os testes (app, tecla, falta de sinal, sensor).
3. O simulador e o carro respondem ao mesmo protocolo.
4. Todo bloco tem texto curto, ícone e exemplo.
5. Qualquer pessoa monta o ambiente de desenvolvimento seguindo o README em até 30 minutos.

## Ritmo de trabalho

- Uma reunião aberta por mês (DATI), com pauta e ata curta.
- Uma *issue* por tarefa, com marco e critérios.
- Revisão de *pull request* em até 7 dias.
- Demonstração curta no fim de cada marco.
- Um registro de decisão para cada escolha grande.

## A confirmar com a organização do evento

- Se haverá espaço e tomada para uma pista de demonstração.
- As regras do Wi-Fi no local.
- Se é possível apresentar na programação oficial ou somente no estande.
