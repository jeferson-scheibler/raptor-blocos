# Pinagem da ESP32 (TTGO T7 V1.3)

Fonte: `firmware/mini_baja_v0/mini_baja.ino`, seção de pinos. Foto da placa em `fotos/pinagem_T7_V1.3.jpg`.

| Função | GPIO | Observação |
|---|---|---|
| Tração, PWM para frente (RPWM) | 25 | ponte BTS7960 (HW-039 ou IBT-2) |
| Tração, PWM para trás (LPWM) | 26 | |
| Tração, habilitar | 27 | resistor de 10 k para GND |
| Seta esquerda (D4184) | 18 | |
| Seta direita (D4184) | 21 | |
| Farol (D4184) | 17 | os dois faróis em um módulo |
| Luz de ré (D4184) | 2 | **pino de boot**: pode atrapalhar a gravação |
| Fita WS2812 (DIN) | 5 | resistor de 330 ohm. **pino de boot** |
| Buzzer (via BC547) | 22 | |
| I2C SDA (VL53L3CX e INA219) | 13 | marcado TCK |
| I2C SCL | 14 | marcado TMS |
| VL53L3CX XSHUT | 4 | |
| Servo do aerofólio (DRS) | 15 | planejado, **pino de boot**, sem código |

## Direção, opção A: motor de passo (plano B atual)

| Sinal | GPIO |
|---|---|
| PUL+ | 32 |
| DIR+ | 33 |
| ENA+ | 23 (opcional) |

PUL-, DIR- e ENA- vão ao GND. Chaves do driver: S1 desligada, S2 ligada, S3 desligada (8 micropassos, 1600 por volta).

## Direção, opção B: motor DC Escap com TB6612 e encoder

| Sinal | GPIO |
|---|---|
| PWMA | 32 |
| AIN1 | 33 |
| AIN2 | 23 |
| STBY | 19 (resistor de 10 k para GND) |
| Encoder A | 34 (10 k para 3V3) |
| Encoder B | 35 (10 k para 3V3) |

## Energia

- Bateria de chumbo 12 V, com fusível principal perto do polo.
- LM2596 (5 V) alimenta a ESP, o sensor, as fitas e o servo.
- Fusíveis de painel: 2 A (LM2596), 1 A (ponte da direção).
- A luz de ré **não** liga em 12 V: usa 5 V com resistor em série (15 a 22 ohm, 5 W).
