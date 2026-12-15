# nucleo

Interpretador do programa. Recebe o programa em JSON, executa passo a passo com relógio próprio e conversa com o carro por uma interface de **Transporte**.

## Responsabilidades

- Executar instruções (esperar, repetir, se, esperar até) sem travar a janela.
- Mandar o estado desejado ao carro a cada 100 ms.
- Parar tudo ao apertar PARAR, ao fechar o programa, ao perder a conexão ou ao dar erro.
- Limitar a velocidade no modo oficina.
- Avisar qual bloco está rodando (para destacar na tela).

## Interface de Transporte (rascunho)

```ts
interface Transporte {
  conectar(): Promise<InfoDoCarro>;      // aperto de mão, devolve o que o carro tem
  enviar(estado: EstadoDesejado): void;  // chamado a cada 100 ms
  parar(): void;                         // vale sempre, sem espera
  aoReceber(f: (e: EstadoDoCarro) => void): void;
  desconectar(): void;
}
```

Implementações: `TransporteWebSocket` (carro real) e `TransporteSimulador` (em `software/simulador/`).
