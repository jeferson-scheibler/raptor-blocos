# Requisitos para o ensino médio

O app será usado por estudantes de 14 a 18 anos, muitas vezes na primeira vez que programam algo. Estas regras valem para toda tela e todo texto.

## 1. Pouca leitura

- Cada bloco tem **ícone grande e uma ou duas palavras**. Exemplo: "Andar", "Seta esquerda".
- Frases de até 8 palavras na interface. Textos de ajuda de uma linha.
- Verbos no imperativo e vocabulário do dia a dia ("Esperar", não "Aguardar temporização").
- Mensagens de erro dizem **o que fazer**, com um desenho. Exemplo: "O carro está desligado. Ligue o carro e tente de novo."
- Todos os textos ficam em `blocos/textos/pt-BR.json`, para poder simplificar e traduzir sem mexer no código.

## 2. Interface clara

- **Modo iniciante** (padrão em oficina): só os blocos essenciais (andar, virar, esperar, repetir, seta, buzina). O modo completo se liga com um clique.
- Categorias por cor e por ícone. Cada categoria tem uma cor fixa (veja [identidade-visual.md](identidade-visual.md)).
- Botões grandes (mínimo de 48 px de altura), bom contraste, funciona com mouse e com tela sensível ao toque.
- Letra legível, mínimo de 16 px na interface e 18 px nos blocos.
- O bloco que está rodando fica **destacado**.
- Nenhuma informação só por cor: sempre há ícone e texto.
- Atalhos simples e sempre listados: `Espaço` para parar, `Ctrl+S` para salvar.
- Desfazer e refazer ilimitados.

## 3. Segurança por padrão

- O carro **não anda** ao conectar. Primeiro o estudante aperta **Ligar**.
- **Modo oficina** é o padrão: tração limitada (valor do protocolo, hoje 40%), velocidade da direção reduzida.
- Antes do primeiro Play de uma sessão, o app mostra uma checagem de 3 itens com desenhos: "Rodas livres? Pista livre? Alguém perto do botão da bateria?".
- O programa não executa nada perigoso por acaso: um bloco "andar" sem tempo ou "repetir para sempre" mostra um aviso e o limite de tempo é padrão (60 s) para o programa inteiro, que pode ser mudado só no modo completo.
- Todo programa começa com **o carro parado** e termina com **o carro parado**.
- O sensor frontal sempre vale mais do que o programa.

## 4. Como parar tudo

Quatro caminhos independentes, cada um funciona sem os outros:

| Caminho | O que faz | Quem decide |
|---|---|---|
| Botão **PARAR** no app, sempre visível e grande | manda `parar` e encerra o programa | app |
| Tecla `Espaço` (e `Esc`) | o mesmo | app |
| Sem sinal por 500 ms (Wi-Fi caiu, app travou, computador fechou) | o carro zera a tração sozinho | carro |
| Sensor de distância abaixo de 40 cm | o carro bloqueia a marcha à frente | carro |
| Interruptor ou desconexão da bateria | corta tudo | pessoa |

O botão PARAR precisa funcionar mesmo se o interpretador estiver ocupado. Ele fala direto com o transporte, sem passar pela fila do programa.

## 5. Acessibilidade

- Contraste mínimo de 4,5 para 1 em texto.
- Navegação por teclado em todas as telas.
- Não depender só de som nem só de cor.
- Tamanho da letra ajustável.
- Testar o app com uma pessoa daltônica (laranja e grafite precisam se distinguir por brilho, não por matiz).

## 6. Privacidade e uso em escola

- Sem conta, sem coleta de dados, sem internet obrigatória.
- Nenhuma foto ou nome de estudante guardado no app.
- Programas salvos em arquivos locais (`.raptor`), que o professor pode recolher.
- Funciona sem internet.

## 7. Aceitação (teste de usabilidade)

Aplicar com 5 estudantes novos por marco (M4 e M5):

1. Ligar o carro sozinho: em até 3 minutos.
2. Fazer o carro andar 2 segundos: em até 5 minutos.
3. Acender a seta e andar: em até 10 minutos.
4. Parar o carro quando pedido: em menos de 2 segundos, 5 de 5 vezes.
5. Pergunta final: "O que você mudaria?" (anotada literalmente).
