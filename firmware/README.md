# Firmware

Código que roda na ESP32 (placa TTGO T7 V1.3) dentro do mini baja.

| Pasta | O que é | Estado |
|---|---|---|
| [mini_baja_v0/](mini_baja_v0/) | Firmware atual: controle pelo celular por HTTP, com todos os módulos | Funciona (cópia de dezembro de 2026) |
| [gerador_da_tela/](gerador_da_tela/) | Script que gera `app.h` (ícones e fontes da tela do celular) | Funciona |
| [raptor_fw/](raptor_fw/) | Firmware novo, dividido em arquivos, com o protocolo do Raptor Blocos | Planejado (M2) |

## Gravar o firmware atual

1. Instale a Arduino IDE e o pacote **esp32 by Espressif Systems**, versão 3.x.
2. Instale a biblioteca **STM32duino VL53L3CX**.
3. Abra `mini_baja_v0/mini_baja.ino`. Troque `WIFI_SENHA` (mínimo de 8 caracteres).
4. Placa: `ESP32 Dev Module`. Grave.

Os pinos estão em [hardware/pinagem.md](../hardware/pinagem.md).

## Antes de gravar, confira

- `TEM_DIRECAO` e `DIRECAO_PASSO` batem com o que está montado no carro.
- `TESTE_DRIVER` está em `0`.
- `FORCA_MAX` começa baixa em um carro novo.

## Problemas conhecidos

- Para gravar, hoje é preciso desconectar cabos (pinos de boot GPIO 2 e 5, talvez 15). Veja a tarefa T-049.
- A direção ainda não está calibrada. Com o tipo Escap, `ESCAP_CURSO = 0` deixa a direção parada.
- Parte do código (fitas, INA219, luz de ré) foi testada só em simulação.
