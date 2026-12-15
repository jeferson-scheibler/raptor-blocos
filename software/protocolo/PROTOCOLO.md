# Protocolo Raptor, versão 1 (rascunho 0.1)

Como o app e o carro conversam. Escrito para ser lido por quem está começando.

## Visão rápida

- Canal: **WebSocket** em `ws://192.168.4.1:81/ws` (endereço padrão do carro como ponto de acesso).
- Formato: uma mensagem por quadro de texto, em **JSON**, em UTF-8.
- Modelo: o app manda o **estado desejado**; o carro aplica dentro de limites seguros e devolve o **estado real**.
- Sinal de vida: o app manda `cmd` a cada 100 ms. Se o carro ficar **500 ms sem ouvir nada**, ele para.
- `parar` é aceita sempre e tem prioridade.

## Regras gerais

1. Toda mensagem tem o campo `t` (tipo).
2. Campos que você não conhece devem ser **ignorados**. Isso deixa app e firmware evoluírem em ritmos diferentes.
3. Números em porcentagem vão de -100 a 100 (inteiros). Distâncias em milímetros. Tensão em milivolts. Tempo em milissegundos.
4. O carro aceita **um controle por vez**. Um segundo recebe `erro` com código `OCUPADO` e é desconectado.
5. Nomes dos campos em português, sem acento, minúsculos, com sublinhado.

## Do app para o carro

### `oi`: aperto de mão

Primeira mensagem depois de conectar.

```json
{"t":"oi","v":1,"app":"0.1.0"}
```

| Campo | Significado |
|---|---|
| `v` | versão do protocolo que o app fala |
| `app` | versão do app, só para registro |

### `cmd`: estado desejado

Enviada a cada 100 ms. Pode trazer só os campos que mudaram: o carro guarda os últimos valores, e usa os valores atuais se o campo não vier.

```json
{"t":"cmd","n":1204,"tracao":40,"direcao":-20,"seta_e":true,"seta_d":false,"alerta":false,"farol":true,"re_luz":false,"buzina":false}
```

| Campo | Tipo | Significado |
|---|---|---|
| `n` | inteiro | número de sequência, sobe a cada mensagem. O carro descarta mensagens mais velhas |
| `tracao` | -100 a 100 | negativo é ré |
| `direcao` | -100 a 100 | negativo é esquerda. 100 é o ângulo máximo configurado no carro |
| `seta_e`, `seta_d` | verdadeiro ou falso | setas. O carro faz o pisca sozinho |
| `alerta` | verdadeiro ou falso | pisca-alerta (as duas setas juntas) |
| `farol` | verdadeiro ou falso | liga ou desliga o farol |
| `re_luz` | verdadeiro ou falso | luz de ré. Se ausente, o carro liga sozinho quando `tracao` for negativa |
| `buzina` | verdadeiro ou falso | buzzer ligado |

O carro **limita** os valores: a tração máxima é a configurada no firmware (e menor ainda em modo oficina), e a marcha à frente é bloqueada pelo sensor.

### `acao`: ações que acontecem uma vez

Para coisas que não são estado.

```json
{"t":"acao","n":1205,"nome":"farol_modo"}
{"t":"acao","n":1206,"nome":"bipe","ms":200}
{"t":"acao","n":1207,"nome":"centralizar"}
```

| Nome | O que faz |
|---|---|
| `farol_modo` | troca o modo do farol (corte curto de energia) |
| `bipe` | bipe de `ms` milissegundos, de 20 a 2000 |
| `centralizar` | refaz a referência (zero) da direção |

### `parar`

```json
{"t":"parar"}
```

O carro zera a tração, liga um freio curto, mantém as luzes e responde com `estado` onde `ligado` é falso. Para voltar a andar, o app precisa mandar `ligar` de novo.

### `ligar`

```json
{"t":"ligar","modo":"oficina"}
```

Depois do `oi` e do `ola`, o carro só obedece depois do `ligar`. O `modo` é `"oficina"` (velocidade limitada) ou `"livre"`.

### `ping`

```json
{"t":"ping","n":77}
```

Responde com `pong`. Serve para medir a latência.

## Do carro para o app

### `ola`: resposta ao `oi`

```json
{"t":"ola","v":1,"fw":"0.1.0","id":"A1B2","tem":["tracao","direcao","setas","farol","buzzer","distancia","bateria"],"limites":{"tracao_oficina":40,"tracao_livre":100,"bloqueio_mm":400,"alerta_mm":1200,"sem_sinal_ms":500}}
```

O campo `tem` lista o que o carro tem. O app **esconde ou desativa** os blocos que o carro não suporta. Se a versão `v` do carro for diferente da do app, o carro responde com `erro` `VERSAO` e os dois mostram uma mensagem clara.

### `estado`

Enviado a cada 100 ms enquanto conectado.

```json
{"t":"estado","n":1204,"ligado":true,"tracao":40,"direcao":-20,"seta_e":true,"seta_d":false,"farol":true,"dist":523,"bloq":false,"bat":{"mv":12100,"pct":82,"sit":"normal"},"falha":null}
```

| Campo | Significado |
|---|---|
| `n` | último `n` aceito |
| `ligado` | o carro aceita comandos de movimento |
| `tracao`, `direcao` | valores **reais** aplicados (podem ser menores que os pedidos) |
| `dist` | distância à frente em mm, ou `-1` se não há nada |
| `bloq` | verdadeiro quando o sensor bloqueia a frente |
| `bat` | `mv` tensão, `pct` carga estimada (ou `null`), `sit` com `normal`, `fraca` ou `carregando` |
| `falha` | `null` ou um texto curto, como `SEM_SENSOR` ou `DIRECAO_PRESA` |

### `pong`

```json
{"t":"pong","n":77,"ms":123456}
```

### `erro`

```json
{"t":"erro","cod":"OCUPADO","msg":"Outro app já está controlando o carro."}
```

| Código | Quando |
|---|---|
| `OCUPADO` | já há um controle conectado |
| `VERSAO` | versões incompatíveis |
| `NAO_LIGADO` | comando de movimento sem `ligar` |
| `INVALIDO` | mensagem malformada |
| `SEM_RECURSO` | pediu algo que o carro não tem (por exemplo, direção) |

`msg` é um texto para mostrar a uma pessoa, em português simples.

## Segurança

| Situação | O que o carro faz |
|---|---|
| 500 ms sem receber nada | zera a tração e fica parado, avisa `falha: "SEM_SINAL"` |
| `parar` recebida | zera a tração, `ligado` vira falso |
| Sensor abaixo de `bloqueio_mm` e tração para frente | ignora o pedido de frente, `bloq` verdadeiro |
| Conexão cai | mesmo que sem sinal |
| Mensagem inválida | `erro INVALIDO`, estado não muda |
| Valor fora da faixa | é limitado à faixa |
| Tração acima do limite do modo | é limitada ao limite |

## Versões e evolução

- Mudança que **quebra** a compatibilidade: sobe `v` (para 2) e o carro e o app dizem claramente qual versão cada um fala.
- Mudança que **acrescenta** campos ou ações: continua em `v: 1`, e o campo `tem` ou os campos opcionais avisam.
- Cada mudança entra no `CHANGELOG.md` do protocolo e nos exemplos de `exemplos/`.

## Exemplo de conversa

```
app   -> {"t":"oi","v":1,"app":"0.1.0"}
carro -> {"t":"ola","v":1,"fw":"0.1.0","id":"A1B2","tem":[...],"limites":{...}}
app   -> {"t":"ligar","modo":"oficina"}
carro -> {"t":"estado","n":0,"ligado":true,...}
app   -> {"t":"cmd","n":1,"tracao":30,"direcao":0,"seta_e":true}
carro -> {"t":"estado","n":1,"ligado":true,"tracao":30,...}
...   (a cada 100 ms)
app   -> {"t":"parar"}
carro -> {"t":"estado","ligado":false,"tracao":0,...}
```

## Como isto se liga ao firmware atual

O firmware atual (`firmware/mini_baja_v0/`) usa HTTP: `/comando?v=&s=`, `/pisca?e=&d=&f=&m=`, `/parar`, `/ligar`, `/ajustes`, `/centralizar`, `/curso`. Os campos novos correspondem assim:

| Protocolo novo | Rota antiga |
|---|---|
| `tracao` | `/comando?v=` |
| `direcao` | `/comando?s=` |
| `seta_e`, `seta_d`, `farol` | `/pisca?e=&d=&f=` |
| `acao farol_modo` | `/pisca?m=1` |
| `ligar` | `/ligar` |
| `parar` | `/parar` |
| `acao centralizar` | `/centralizar` |

Detalhes que o firmware novo precisa decidir: luz de ré e buzina entram como campos do estado (hoje a ré e o bipe são decididos pelo próprio carro).
