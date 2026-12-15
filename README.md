![Raptor Blocos: programe um mini baja arrastando blocos](docs/identidade/raptor-banner.png)

# Raptor Blocos

Programa de computador, aberto e gratuito, para controlar um mini baja montando blocos, no estilo do LEGO Mindstorms EV3. Você monta o programa, aperta Play e o carro anda, pisca e buzina. Sem o carro por perto, um simulador na tela cumpre o mesmo papel.

> Status: planejamento. O app ainda não existe. O plano e a estrutura estão em [docs/plano-de-trabalho.md](docs/plano-de-trabalho.md).

## Para quem é

- Estudantes do ensino médio, em oficinas e feiras.
- Equipes de Baja e estudantes de engenharia que querem ver como software, eletrônica e mecânica funcionam juntos num veículo.
- Colegas de Engenharia de Software e de Engenharia da Computação que querem um projeto real para portfólio e extensão.

A primeira apresentação pública será no SAE Baja Sul, de 13 a 15 de novembro de 2027.

## O que os blocos controlam

| Módulo | Blocos |
|---|---|
| Tração | Andar para frente e para trás, velocidade, parar |
| Direção | Virar para os lados, centralizar |
| Sinaleiros | Setas, pisca-alerta, luz de ré |
| Farol | Ligar, desligar, trocar o modo |
| Buzzer | Buzina e bipes |
| Sensores | Distância à frente, bateria |

O botão PARAR fica sempre visível e funciona mesmo se o programa travar. Os requisitos de segurança estão em [docs/requisitos-ensino-medio.md](docs/requisitos-ensino-medio.md).

## Origem e organização

O projeto parte do Mini Baja da Engenharia Mecânica da Univates, que construiu as carcaças dos carros, hoje nos Laboratórios das Engenharias, no 4º andar do Prédio 11. O software e a eletrônica ficam a cargo dos cursos de Engenharia de Software e de Engenharia da Computação.

Quem organiza o projeto e puxa o grupo é o DATI (Diretório Acadêmico de Tecnologia da Informação). Ele reúne as pessoas dos cursos, divulga as tarefas, agenda reuniões e oficinas e representa o projeto perante a universidade, as escolas e a organização do evento.

## Pastas

```
software/    app de blocos, interpretador, simulador e protocolo
firmware/    código da placa ESP32 que fica no carro
hardware/    esquemas, lista de materiais, placa, gabaritos e peças 3D
docs/        plano, arquitetura, decisões, guias e roteiro de tarefas
```

Cada pasta tem um `README.md` com o que há nela.

## Por onde começar

| Eu quero... | Leia |
|---|---|
| Entender a ideia e o plano | [docs/visao.md](docs/visao.md) e [docs/plano-de-trabalho.md](docs/plano-de-trabalho.md) |
| Ver como as peças se ligam | [docs/arquitetura.md](docs/arquitetura.md) |
| Conhecer as tecnologias e o que falta decidir | [docs/tecnologias.md](docs/tecnologias.md) |
| Ajudar com código, hardware ou texto | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Escolher uma tarefa | [docs/roteiro/README.md](docs/roteiro/README.md) |
| Montar o carro | [hardware/README.md](hardware/README.md) |
| Dar uma oficina | [docs/guias/oficina-ensino-medio.md](docs/guias/oficina-ensino-medio.md) |
| Consultar um termo | [docs/glossario.md](docs/glossario.md) |

## Como participar

O projeto é aberto a todos os colegas. Há duas formas de participar:

- sugerir uma melhoria, abrindo uma *issue*;
- assumir uma tarefa do [roteiro](docs/roteiro/README.md) (há tarefas de código, eletrônica, texto, teste e desenho, e não é necessário saber tudo).

Antes da primeira contribuição, leia o [CONTRIBUTING.md](CONTRIBUTING.md) e o [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Licenças

- Código (`software/` e `firmware/`): MIT.
- Documentação e hardware (`docs/` e `hardware/`): CC BY-SA 4.0.

Detalhes em [LICENCAS.md](LICENCAS.md).

## Segurança

O carro tem motor, bateria de chumbo de 12 V e partes que giram. Leia o [SECURITY.md](SECURITY.md) e siga as regras dos guias antes de ligar.
