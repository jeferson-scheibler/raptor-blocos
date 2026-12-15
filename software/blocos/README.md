# blocos

Definição dos blocos (Blockly), caixa de ferramentas, ícones, textos e conversão dos blocos para o programa em JSON.

Planejado para o marco M1 (3 blocos) e M3 (todos do MVP).

## Lista de blocos do MVP

| Categoria | Blocos |
|---|---|
| Começar | quando começar |
| Movimento | andar (frente ou ré, velocidade, tempo), parar, virar (esquerda, direita, ângulo), centralizar |
| Luzes | seta esquerda, seta direita, pisca-alerta, farol (ligar, desligar, trocar modo), luz de ré |
| Som | buzina (ligar, desligar), bipe (duração) |
| Sensores | distância à frente (número), obstáculo à frente (sim ou não), bateria (número) |
| Controle | esperar (segundos), repetir (vezes), para sempre, se e senão, esperar até |
| Contas | números, comparações, e, ou, não |

Cada bloco precisa de: nome curto, ícone, cor da categoria, texto de ajuda de uma linha, exemplo em `docs/guias/exemplos/` e teste de conversão.
