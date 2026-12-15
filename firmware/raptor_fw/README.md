# raptor_fw

Firmware novo do carro, previsto para o marco M2.

## Estrutura planejada

```
raptor_fw/
  raptor_fw.ino        so setup() e loop()
  config.h             ajustes e pinos
  segredos.example.h   modelo para criar segredos.h (nunca versionar o real)
  protocolo.*          WebSocket e mensagens
  seguranca.*          sem sinal, parar, limites, bloqueio do sensor
  tracao.*  direcao.*  luzes.*  buzzer.*  sensor.*  bateria.*
  testes/              testes de bancada e de compatibilidade
```

## Regras

- Segurança em um módulo só, pequeno e bem testado.
- Nenhuma senha no código: `segredos.h` fica fora do Git.
- Cada módulo funciona com `TEM_X = false`, para montar o carro por partes.
- Mudanças no protocolo seguem [software/protocolo/PROTOCOLO.md](../../software/protocolo/PROTOCOLO.md).
