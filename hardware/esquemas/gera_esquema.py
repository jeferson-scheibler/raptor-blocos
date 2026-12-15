# Gera os esquemas de ligacao do mini baja (precisa de matplotlib).
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

AQUI = os.path.dirname(os.path.abspath(__file__))
V12, V5, V33 = '#e8620c', '#b3261e', '#1f6f8b'
NEG, SIN, TXT = '#2b2e34', '#6b7079', '#1d1f23'
CAIXA, FUNDO = '#f1f1ef', '#ffffff'


def folha(w, h):
    fig, ax = plt.subplots(figsize=(w / 10, h / 10), dpi=170)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)          # y cresce para baixo
    ax.axis('off')
    return fig, ax


def texto(ax, x, y, s, t=11, cor=TXT, ha='left', va='center', forte=False, fundo=False):
    ax.text(x, y, s, fontsize=t, color=cor, ha=ha, va=va, zorder=8, linespacing=1.35,
            fontweight='bold' if forte else 'normal',
            bbox=dict(fc=FUNDO, ec='none', pad=1.2) if fundo else None)


def bloco(ax, x, y, w, h, cor=CAIXA, borda=NEG):
    ax.add_patch(Rectangle((x, y), w, h, fc=cor, ec=borda, lw=1.4, zorder=3))


def fio(ax, pontos, cor, lw=2.2, tracejado=False):
    xs, ys = zip(*pontos)
    ax.plot(xs, ys, color=cor, lw=lw, zorder=2, solid_joinstyle='miter',
            ls=(0, (4, 2.5)) if tracejado else '-')


def no(ax, x, y, cor):
    ax.add_patch(Circle((x, y), 0.65, fc=cor, ec=cor, zorder=6))


def fusivel(ax, x, y, valor, nota):
    bloco(ax, x, y - 2.6, 13, 5.2, FUNDO, V12)
    texto(ax, x + 6.5, y, valor, 11, ha='center', forte=True)
    texto(ax, x + 6.5, y + 5, nota, 8.5, SIN, ha='center', fundo=True)


# ------------------------------------------------------------------ folha 1
def energia():
    fig, ax = folha(190, 150)
    texto(ax, 5, 6, 'Mini baja: alimentação', 22, forte=True)
    for i, (cor, nome) in enumerate([(V12, '+12 V'), (V5, '+5 V'), (NEG, 'negativo comum')]):
        fio(ax, [(105 + i * 22, 6), (111 + i * 22, 6)], cor, 3.5)
        texto(ax, 112.5 + i * 22, 6, nome, 10)

    BUS, NB = 16, 180          # barramentos: positivo e negativo

    # bateria e fusivel principal
    bloco(ax, 5, 14, 24, 13)
    texto(ax, 17, 18, 'Bateria 12 V', 12, ha='center', forte=True)
    texto(ax, 11, 24, '+', 15, V12, ha='center', forte=True)
    texto(ax, 25, 23.5, '−', 15, NEG, ha='center', forte=True)
    fio(ax, [(29, 20), (NB, 20), (NB, 136)], NEG, 3.5)
    fio(ax, [(11, 27), (11, 33), (21, 33)], V12, 3.5)
    fio(ax, [(41, 33), (42, 33), (42, 42), (BUS, 42), (BUS, 128)], V12, 3.5)
    bloco(ax, 21, 30.4, 20, 5.2, FUNDO, V12)
    texto(ax, 31, 33, '20 A', 11, ha='center', forte=True)
    texto(ax, 43, 33, 'Fusível principal, perto da bateria (20 A provisório).\n'
          'Todo o positivo do carro passa por ele antes de se dividir.', 9.5)
    def negativo(y, x):
        fio(ax, [(x, y), (NB, y)], NEG)
        no(ax, NB, y, NEG)

    dist = 46                  # primeiro ramo, ja depois do fusivel principal

    texto(ax, 108, 21 + 12, 'O botão desliga só a ESP e o encoder.\n'
          'Para cortar tudo, desconecte a bateria.', 12, V5, forte=True)

    # 1. tracao
    y = dist + 6
    no(ax, BUS, y, V12)
    fio(ax, [(BUS, y), (112, y)], V12, 3.5)
    texto(ax, 66, y - 2.6, 'fio grosso, 4 mm², direto (sem botão)', 9.5, ha='center')
    bloco(ax, 112, y - 5, 48, 15)
    texto(ax, 114, y, 'B+', 10, forte=True)
    texto(ax, 158, y, 'B−', 10, ha='right', forte=True)
    texto(ax, 136, y - 1.5, 'HW-039', 13, ha='center', forte=True)
    texto(ax, 136, y + 5.5, 'M+ e M−: motor de tração', 10, ha='center')
    negativo(y, 160)

    # 2. eletronica: porta-fusivel, botao, regulador
    y = 76
    no(ax, BUS, y, V12)
    fio(ax, [(BUS, y), (24, y)], V12)
    fusivel(ax, 24, y, '2 A', 'porta-fusível 1')
    fio(ax, [(37, y), (46, y)], V12)
    bloco(ax, 46, y - 4, 18, 8, FUNDO, V12)
    texto(ax, 55, y, 'Botão', 11, ha='center', forte=True)
    texto(ax, 55, y - 6.5, 'testar os 3 pinos antes', 8.5, SIN, ha='center')
    fio(ax, [(64, y), (78, y)], V12)
    texto(ax, 76.5, y - 2, 'IN+', 9, ha='right')
    bloco(ax, 78, y - 5, 25, 14)
    texto(ax, 90.5, y - 1, 'LM2596', 12, ha='center', forte=True)
    texto(ax, 90.5, y + 4.5, 'saída em 5,0 V', 9.5, ha='center')
    fio(ax, [(103, y), (123, y)], V5, 2.6)
    texto(ax, 113, y - 2.2, 'OUT+ no 5V', 9, V5, ha='center')
    bloco(ax, 123, y - 5, 37, 14)
    texto(ax, 141.5, y - 1, 'ESP32', 12, ha='center', forte=True)
    texto(ax, 141.5, y + 4.5, 'TTGO T7 V1.3', 9.5, ha='center')
    texto(ax, 158, y - 2.5, 'GND', 8.5, ha='right')
    negativo(y, 160)
    fio(ax, [(90.5, y + 9), (90.5, y + 13), (NB, y + 13)], NEG)
    no(ax, NB, y + 13, NEG)
    texto(ax, 112, y + 11, 'IN− e OUT− do regulador', 9)
    # encoder, depois do botao
    no(ax, 70, y, V12)
    fio(ax, [(70, y), (70, y + 19), (78, y + 19)], V12, 1.8, True)
    bloco(ax, 78, y + 16, 54, 6, FUNDO, SIN)
    texto(ax, 105, y + 19, 'Encoder: marrom +12 V, azul no negativo', 9.5, ha='center')
    fio(ax, [(132, y + 19), (NB, y + 19)], NEG, 1.8, True)
    no(ax, NB, y + 19, NEG)
    texto(ax, 156, y + 17, 'azul e malha do cabo', 9, ha='center')

    # 3. direcao
    y = 108
    no(ax, BUS, y, V12)
    fio(ax, [(BUS, y), (24, y)], V12)
    fusivel(ax, 24, y, '1 A', 'porta-fusível 2')
    fio(ax, [(37, y), (112, y)], V12)
    texto(ax, 109, y - 2, 'VM (máximo 13,5 V)', 9, ha='right')
    bloco(ax, 112, y - 4, 48, 11)
    texto(ax, 136, y - 0.8, 'TB6612FNG', 12, ha='center', forte=True)
    texto(ax, 136, y + 4, 'AO1 e AO2: motor da direção', 9.5, ha='center')
    texto(ax, 158, y - 2, 'GND', 8.5, ha='right')
    negativo(y, 160)
    texto(ax, 52, y + 3.5, 'capacitor 470 µF / 25 V entre VM e GND, junto da placa', 10)

    # 4. piscas e buzzer
    y = 128
    fio(ax, [(BUS, y), (24, y)], V12)
    fusivel(ax, 24, y, '0,5 A', 'porta-fusível externo')
    fio(ax, [(37, y), (146, y)], V12)
    for x, nome, lado in [(50, 'D4184 esquerdo', 'esquerda'), (96, 'D4184 direito', 'direita')]:
        xv = x + 5
        no(ax, xv, y, V12)
        fio(ax, [(xv, y), (xv, y + 4)], V12)
        bloco(ax, x, y + 4, 40, 12)
        texto(ax, xv, y + 6.2, 'VIN+', 8.5, ha='center')
        texto(ax, x + 35, y + 13.8, 'VIN−', 8.5, ha='center')
        texto(ax, x + 20, y + 8.3, nome, 11, ha='center', forte=True)
        texto(ax, x + 18, y + 12.2, f'OUT+ e OUT−: fita {lado}', 8.8, ha='center')
        fio(ax, [(x + 35, y + 16), (x + 35, 136 + 10.5)], NEG)
        no(ax, x + 35, 146.5, NEG)
    bloco(ax, 146, y - 4, 27, 12)
    texto(ax, 159.5, y - 1, 'Buzzer', 12, ha='center', forte=True)
    texto(ax, 159.5, y + 3.2, 'vermelho: +12 V\npreto: no BC547', 8.8, ha='center')
    fio(ax, [(NB, 136), (NB, 146.5), (85, 146.5)], NEG, 3.5)

    fig.savefig(os.path.join(AQUI, '1_alimentacao.png'), facecolor=FUNDO)
    plt.close(fig)


# ------------------------------------------------------------------ folha 2
def sinais():
    fig, ax = folha(190, 152)
    texto(ax, 5, 6, 'Mini baja: fios de sinal da ESP32', 22, forte=True)
    texto(ax, 5, 12.5, 'Os negativos da bateria, da ESP e de todos os módulos ficam unidos.', 11)

    EE, ED = 74, 116           # bordas da ESP
    bloco(ax, EE, 18, ED - EE, 112, '#2b2e34')
    texto(ax, 95, 24, 'ESP32', 16, '#ffffff', ha='center', forte=True)
    texto(ax, 95, 29.5, 'TTGO T7 V1.3', 10, '#d5d7da', ha='center')

    def modulo(x, y, w, h, nome, rodape):
        bloco(ax, x, y, w, h)
        texto(ax, x + w / 2, y + 4, nome, 12, ha='center', forte=True)
        if rodape:
            texto(ax, x + w / 2, y + h - 4.3, rodape, 9, SIN, ha='center')

    def ligacao(lado, y, gpio, destino, cor=V12, fim=None, trac=False):
        if lado == 'e':
            fio(ax, [(EE, y), (fim or 40, y)], cor, 2.2, trac)
            texto(ax, EE + 2, y, gpio, 10.5, '#ffffff', forte=True)
            texto(ax, 38, y, destino, 10.5, ha='right', forte=True)
            no(ax, EE, y, cor)
        else:
            fio(ax, [(ED, y), (fim or 150, y)], cor, 2.2, trac)
            texto(ax, ED - 2, y, gpio, 10.5, '#ffffff', ha='right', forte=True)
            texto(ax, 152, y, destino, 10.5, forte=True)
            no(ax, ED, y, cor)

    def resistor(x, y, valor, ate, cor):
        """Resistor pendurado do fio em (x, y) ate o ponto escrito em 'ate'."""
        no(ax, x, y, cor)
        fio(ax, [(x, y), (x, y + 2)], cor, 1.4)
        ax.add_patch(Rectangle((x - 1.1, y + 2), 2.2, 3.2, fc=FUNDO, ec=NEG, lw=1.2, zorder=5))
        texto(ax, x + 2, y + 3.5, f'{valor}\npara {ate}', 8.8, fundo=True)

    # esquerda
    modulo(5, 19, 35, 42, 'HW-039', 'VCC no 3V3\nGND no GND')
    ligacao('e', 29, 'GPIO 25', 'RPWM')
    ligacao('e', 36, 'GPIO 26', 'LPWM')
    ligacao('e', 43, 'GPIO 27', 'R_EN + L_EN')
    resistor(46, 43, '10 kΩ', 'GND', V12)

    modulo(5, 67, 35, 40, 'VL53L3CX', 'VIN no 3V3\nGND no GND')
    ligacao('e', 77, 'GPIO 13 (TCK)', 'SDA', V33)
    ligacao('e', 84, 'GPIO 14 (TMS)', 'SCL', V33)
    ligacao('e', 91, 'GPIO 4', 'XSHUT', V33)

    modulo(5, 111, 35, 10, '', '')
    texto(ax, 7, 116, 'D4184 esq.', 11, forte=True)
    ligacao('e', 116, 'GPIO 18', 'TRIG')
    modulo(5, 123, 35, 10, '', '')
    texto(ax, 7, 128, 'D4184 dir.', 11, forte=True)
    ligacao('e', 128, 'GPIO 21', 'TRIG')
    texto(ax, 5, 137, 'O GND ao lado do TRIG vai no GND da ESP, nos dois.', 9.5)

    # direita
    modulo(150, 19, 35, 48, 'TB6612FNG', 'VCC no 3V3\nGND no GND')
    ligacao('d', 29, 'GPIO 32', 'PWMA')
    ligacao('d', 36, 'GPIO 33', 'AIN1')
    ligacao('d', 43, 'GPIO 23', 'AIN2')
    ligacao('d', 50, 'GPIO 19', 'STBY')
    resistor(122, 50, '10 kΩ', 'GND', V12)

    modulo(150, 68, 35, 32, 'Encoder', 'laranja (Z):\nisolado')
    texto(ax, 145, 71, 'só depois do teste', 9.5, V5, ha='right', forte=True)
    ligacao('d', 76, 'GPIO 34', 'preto (A)', SIN, trac=True)
    resistor(122, 76, '10 kΩ', '3V3', SIN)
    ligacao('d', 85.5, 'GPIO 35', 'branco (B)', SIN, trac=True)
    resistor(122, 85.5, '10 kΩ', '3V3', SIN)

    # buzzer com BC547
    y = 111
    fio(ax, [(ED, y), (150, y)], V12)
    no(ax, ED, y, V12)
    texto(ax, ED - 2, y, 'GPIO 22', 10.5, '#ffffff', ha='right', forte=True)
    ax.add_patch(Rectangle((126, y - 1.6), 9, 3.2, fc=FUNDO, ec=NEG, lw=1.2, zorder=5))
    texto(ax, 130.5, y - 4, '1 kΩ', 9.5, ha='center')
    resistor(138, y, '10 kΩ', 'GND', V12)
    modulo(150, 103, 35, 29, 'BC547', '')
    texto(ax, 152, 111, '2  base', 10.5, forte=True)
    texto(ax, 152, 118, '1  coletor: fio preto\n    do buzzer', 10)
    texto(ax, 152, 126, '3  emissor: GND', 10)

    # pernas do transistor
    bloco(ax, 124, 122, 18, 11, '#3a3d44')
    texto(ax, 133, 126, 'BC547', 10, '#ffffff', ha='center', forte=True)
    texto(ax, 133, 130, 'lado plano', 8, '#d5d7da', ha='center')
    for i, n in enumerate('123'):
        fio(ax, [(128 + i * 5, 133), (128 + i * 5, 138)], NEG, 1.8)
        texto(ax, 128 + i * 5, 140.5, n + ' ' + 'CBE'[i], 10, ha='center', forte=True)

    texto(ax, 5, 146,
          'Todos os "3V3" saem do pino 3V3 da ESP. Nunca ligue 12 V em um pino da ESP.\n'
          'Para usar o USB, solte antes o fio de 5 V do LM2596 do pino 5V.', 11, forte=True)

    fig.savefig(os.path.join(AQUI, '2_sinais.png'), facecolor=FUNDO)
    plt.close(fig)


energia()
sinais()
print('ok')
