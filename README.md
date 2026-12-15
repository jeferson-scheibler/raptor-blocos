![Raptor Blocos: programe um mini baja arrastando blocos](docs/identidade/raptor-banner.png)

# Raptor Blocos

Programe um mini baja de verdade arrastando blocos.

O Raptor Blocos é um programa para computador, aberto e gratuito, no estilo dos kits educacionais de robótica (como o LEGO Mindstorms EV3). Você monta um programa com blocos coloridos, aperta Play e o mini baja anda, pisca, buzina e desvia de obstáculos. Se não tiver o carro por perto, um simulador na própria tela faz o mesmo papel.

> Status: **planejamento e estrutura**. O app ainda não existe. Esta etapa define o plano, a arquitetura e a organização para que mais gente possa construir junto. Veja o andamento em [docs/plano-de-trabalho.md](docs/plano-de-trabalho.md).

## Para quem é

- **Estudantes do ensino médio**, em oficinas e feiras: poucos textos, ícones grandes, resultado imediato.
- **Equipes de Baja e estudantes de engenharia**: ver como software, eletrônica e mecânica se encontram em um veículo, e mexer no código por baixo dos blocos.
- **Colegas de Engenharia de Software e Engenharia da Computação** que querem uma vitrine real para portfólio e projeto de extensão.

A primeira apresentação pública está prevista para o **SAE Baja Sul, de 13 a 15 de novembro de 2027**.

## O que o mini baja faz

| Módulo | O que os blocos controlam |
|---|---|
| Tração | Andar para frente e para trás, velocidade, parar |
| Direção | Virar para a esquerda e para a direita, centralizar |
| Sinaleiros | Setas, pisca-alerta e luz de ré |
| Farol | Ligar e desligar, trocar o modo |
| Buzzer | Buzina e bipes |
| Sensores | Distância à frente (obstáculo), bateria |

Um botão de **PARAR** fica sempre visível e funciona mesmo se o programa travar. Veja os requisitos de segurança em [docs/requisitos-ensino-medio.md](docs/requisitos-ensino-medio.md).

## De onde vem

O Raptor Blocos nasce do projeto **Mini Baja**, elaborado pela **Engenharia Mecânica** da Univates, que fez as carcaças dos Mini Bajas. Os carros estão disponíveis nos **Laboratórios das Engenharias, no 4º andar do Prédio 11 da Univates**. O software e a eletrônica são construídos pelos cursos de **Engenharia de Software** e de **Engenharia da Computação**, com organização do **DATI (Diretório Acadêmico de Tecnologia da Informação)**.

## Quem organiza

O **DATI** é a entidade que organiza o projeto e puxa à frente o grupo. Ele abre a construção para os colegas, reúne as pessoas dos cursos, divulga as tarefas, agenda reuniões e oficinas e é o canal oficial do projeto com a universidade, as escolas e a organização do evento.

## Como o projeto está organizado

```
raptor-blocos/
  software/    app de blocos, interpretador, simulador e protocolo
  firmware/    código da placa ESP32 que fica no carro
  hardware/    esquemas, lista de materiais, placa, gabaritos e peças 3D
  docs/        plano, arquitetura, decisões, guias e roteiro de tarefas
```

Cada pasta tem seu próprio `README.md` explicando o que há nela e como começar.

## Por onde começar

| Eu quero... | Leia |
|---|---|
| Entender a ideia e o plano | [docs/visao.md](docs/visao.md) e [docs/plano-de-trabalho.md](docs/plano-de-trabalho.md) |
| Entender como as peças conversam | [docs/arquitetura.md](docs/arquitetura.md) |
| Ajudar com código, hardware ou textos | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Escolher uma tarefa | [docs/roteiro/README.md](docs/roteiro/README.md) |
| Montar o carro | [hardware/README.md](hardware/README.md) |
| Dar uma oficina | [docs/guias/oficina-ensino-medio.md](docs/guias/oficina-ensino-medio.md) |
| Saber o significado das palavras | [docs/glossario.md](docs/glossario.md) |

## Como participar

O projeto é organizado pelo DATI e aberto a todos os colegas. Qualquer pessoa pode sugerir melhorias abrindo uma *issue*, e quem quiser mexer em algo pode pegar uma tarefa do roteiro. Não precisa saber tudo: há tarefas de código, de eletrônica, de texto, de teste e de desenho.

Leia o [CONTRIBUTING.md](CONTRIBUTING.md) e o [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) antes da primeira contribuição.

## Licenças

- Código (`software/`, `firmware/`): **MIT**.
- Documentação e hardware (`docs/`, `hardware/`): **CC BY-SA 4.0**.

Detalhes em [LICENCAS.md](LICENCAS.md).

## Segurança

O carro tem motor, bateria de chumbo de 12 V e partes que giram. Leia o [SECURITY.md](SECURITY.md) e siga sempre as regras de segurança dos guias antes de ligar.
