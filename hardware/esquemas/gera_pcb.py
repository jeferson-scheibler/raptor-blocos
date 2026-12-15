"""Esquema elétrico da placa do mini baja (T7 em soquete, fichas Phoenix de 3,5 mm).
Gera pcb_1_esquema e pcb_2_lista (SVG e PNG). Nomes iguais em duas pontas são o mesmo fio."""
import glob
import os
import subprocess

FONTE = 'DejaVu Sans, Arial, sans-serif'
FUNDO, TINTA, GRAF, CINZA, CLARO = '#edebe6', '#1d1f23', '#2b2e34', '#8a8f98', '#f7f6f2'
COR = {'+12V': '#c0392b', '5V': '#d35400', '5V_ESP': '#d35400', '3V3': '#b9770e', 'GND': '#2b2e34'}


def cor_rede(n):
    return COR.get(n, '#1f4f9e')


class Svg:
    def __init__(self, w, h, titulo, sub):
        self.w, self.h, self.p = w, h, []
        self.t(40, 62, titulo, 38, TINTA, peso=700)
        self.t(40, 98, sub, 19, '#4a4e55')

    def t(self, x, y, s, tam=15, cor=TINTA, ancora='start', peso=400):
        for i, l in enumerate(s.split('\n')):
            l = l.replace('&', '&amp;').replace('<', '&lt;')
            self.p.append(f'<text x="{x}" y="{y + i * tam * 1.3:.1f}" font-size="{tam}" fill="{cor}" text-anchor="{ancora}" '
                          f'font-weight="{peso}" font-family="{FONTE}">{l}</text>')

    def r(self, x, y, w, h, cor='none', borda='none', rx=0, sw=1.5, extra=''):
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{cor}" stroke="{borda}" stroke-width="{sw}" {extra}/>')

    def l(self, x1, y1, x2, y2, cor=GRAF, w=2.5, extra=''):
        self.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{cor}" stroke-width="{w}" stroke-linecap="round" {extra}/>')

    def c(self, x, y, r, cor='none', borda=GRAF, sw=2):
        self.p.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{cor}" stroke="{borda}" stroke-width="{sw}"/>')

    def path(self, d, cor=GRAF, w=2.5, fill='none'):
        self.p.append(f'<path d="{d}" fill="{fill}" stroke="{cor}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')

    def salvar(self, nome):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
               f'<rect width="100%" height="100%" fill="{FUNDO}"/>' + ''.join(self.p) + '</svg>')
        open(nome + '.svg', 'w').write(svg)
        return os.path.abspath(nome + '.svg')


def pino(s, x, y, rede, lado, tam=15):
    """Ponta de fio com o nome da rede. lado: l, r, u, d (para onde o nome aponta)."""
    cor = cor_rede(rede)
    dx = {'l': -26, 'r': 26}.get(lado, 0)
    dy = {'u': -22, 'd': 22}.get(lado, 0)
    s.l(x, y, x + dx, y + dy, cor, 2.5)
    s.c(x + dx, y + dy, 3.5, cor, cor, 1)
    if lado == 'r':
        s.t(x + dx + 8, y + 5, rede, tam, cor, 'start', 700)
    elif lado == 'l':
        s.t(x + dx - 8, y + 5, rede, tam, cor, 'end', 700)
    elif lado == 'u':
        s.t(x, y + dy - 10, rede, tam, cor, 'middle', 700)
    else:
        s.t(x, y + dy + 20, rede, tam, cor, 'middle', 700)


def terminal(s, x, y, cod, titulo, pinos, lado, w=300):
    """Ficha de 8 vias. Pinos saem para o lado indicado."""
    h = 30 + 30 * len(pinos)
    s.r(x, y, w, h, CLARO, GRAF, 5, 1.8)
    s.r(x, y, w, 30, GRAF, GRAF, 5, 1.8)
    s.t(x + 10, y + 21, f'{cod}  {titulo}', 14.5, '#ffffff', peso=700)
    for i, (rot, rede, grp) in enumerate(pinos):
        yy = y + 30 + 15 + 30 * i
        if grp:
            s.r(x + 1, yy - 15, w - 2, 30, '#ecebe4')
        s.l(x + 1, yy - 15, x + w - 1, yy - 15, '#d5d3cc', 1)
        px = x + w if lado == 'r' else x
        s.t(x + 34 if lado == 'r' else x + 10, yy + 5, rot, 14, TINTA)
        s.t(x + 12 if lado == 'r' else x + w - 14, yy + 5, str(i + 1), 12, CINZA, 'start' if lado == 'r' else 'end', 700)
        s.c(px, yy, 6.5, '#d9d6cc', GRAF, 1.8)
        s.l(px - 3.5, yy - 3.5, px + 3.5, yy + 3.5, GRAF, 1.5)
        pino(s, px, yy, rede, lado)
    return h


def resistor_h(s, x, y, val, rot, tracejado=False):
    das = 'stroke-dasharray="6 4"' if tracejado else ''
    s.l(x, y, x + 20, y)
    s.r(x + 20, y - 8, 44, 16, 'none', GRAF, 2, 2.2, extra=das)
    s.l(x + 64, y, x + 84, y)
    s.t(x + 42, y - 16, rot, 13, TINTA, 'middle', 700)
    s.t(x + 42, y + 28, val, 13, '#4a4e55', 'middle')


def resistor_v(s, x, y, val, rot):
    s.l(x, y, x, y + 20)
    s.r(x - 8, y + 20, 16, 44, 'none', GRAF, 2, 2.2)
    s.l(x, y + 64, x, y + 84)
    s.t(x + 18, y + 38, rot, 13, TINTA, 'start', 700)
    s.t(x + 18, y + 55, val, 13, '#4a4e55')


def capacitor_v(s, x, y, rot, val):
    s.l(x, y, x, y + 28)
    s.l(x - 15, y + 28, x + 15, y + 28, GRAF, 3)
    s.path(f'M {x - 15} {y + 44} Q {x} {y + 34} {x + 15} {y + 44}', GRAF, 3)
    s.l(x, y + 40, x, y + 70)
    s.t(x - 22, y + 24, '+', 15, TINTA, 'end', 700)
    s.t(x + 24, y + 33, rot, 13, TINTA, 'start', 700)
    s.t(x + 24, y + 50, val, 13, '#4a4e55')


def diodo_h(s, x, y, rot, val):
    s.l(x, y, x + 28, y)
    s.path(f'M {x + 28} {y - 14} L {x + 28} {y + 14} L {x + 56} {y} Z', GRAF, 2.2, CLARO)
    s.l(x + 56, y - 14, x + 56, y + 14, GRAF, 3)
    s.l(x + 56, y, x + 84, y)
    s.t(x + 42, y - 24, rot, 13, TINTA, 'middle', 700)
    s.t(x + 42, y + 34, val, 13, '#4a4e55', 'middle')


def diodo_v(s, x, y, rot, val):
    """Catodo (barra) em cima."""
    s.l(x, y, x, y + 22)
    s.l(x - 14, y + 22, x + 14, y + 22, GRAF, 3)
    s.path(f'M {x - 14} {y + 50} L {x + 14} {y + 50} L {x} {y + 22} Z', GRAF, 2.2, CLARO)
    s.l(x, y + 50, x, y + 72)
    s.t(x + 24, y + 38, rot, 13, TINTA, 'start', 700)
    s.t(x + 24, y + 55, val, 13, '#4a4e55')


def npn(s, cx, cy, rot, val):
    s.c(cx, cy, 28, 'none', GRAF, 2.2)
    s.l(cx - 8, cy - 15, cx - 8, cy + 15, GRAF, 3.5)
    s.l(cx - 48, cy, cx - 8, cy)
    s.l(cx - 8, cy - 7, cx + 14, cy - 21)
    s.l(cx + 14, cy - 21, cx + 14, cy - 50)
    s.l(cx - 8, cy + 7, cx + 14, cy + 21)
    s.l(cx + 14, cy + 21, cx + 14, cy + 50)
    s.path(f'M {cx + 14} {cy + 21} L {cx + 5} {cy + 19} M {cx + 14} {cy + 21} L {cx + 11} {cy + 12}', GRAF, 2.2)
    s.t(cx + 40, cy - 4, rot, 13, TINTA, 'start', 700)
    s.t(cx + 40, cy + 13, val, 13, '#4a4e55')
    s.t(cx + 22, cy - 28, 'C', 11, CINZA, 'start', 700)
    s.t(cx + 22, cy + 38, 'E', 11, CINZA, 'start', 700)
    s.t(cx - 44, cy - 8, 'B', 11, CINZA, 'start', 700)


# ---- dados: 5 fichas de 8 vias (STL 1550/08G), cada uma em 4 machos de 2 vias (AK 1550/02)
# pino: (rótulo, rede, grupo). O grupo só serve para sombrear as linhas.
ESQ = [
    ('B1', 'Energia e buzzer', [
        ('12 V da linha (fusível 1 A)', '+12V', 0), ('GND da linha de 12 V', 'GND', 0),
        ('5 V do LM2596', '5V', 1), ('GND do LM2596', 'GND', 1),
        ('Buzzer + (vermelho)', '+12V', 0), ('Buzzer − (preto)', 'BZ_NEG', 0),
        ('GND extra', 'GND', 1), ('GND extra', 'GND', 1)]),
    ('B2', 'Tração e servo', [
        ('HW-039 RPWM', 'RPWM', 0), ('HW-039 LPWM', 'LPWM', 0), ('HW-039 R_EN e L_EN', 'EN_TRACAO', 0),
        ('HW-039 VCC', '3V3', 0), ('HW-039 GND', 'GND', 0),
        ('Servo 5 V (vermelho)', '5V', 1), ('Servo sinal (laranja)', 'SERVO', 1), ('Servo GND (marrom)', 'GND', 1)]),
    ('B3', 'Direção e INA219', [
        ('WD-2404 PUL+', 'PUL', 0), ('WD-2404 DIR+', 'DIR', 0), ('WD-2404 ENA+', 'ENA', 0),
        ('WD-2404 PUL−, DIR−, ENA−', 'GND', 0),
        ('INA219 VCC', '3V3', 1), ('INA219 GND', 'GND', 1), ('INA219 SCL', 'SCL', 1), ('INA219 SDA', 'SDA', 1)]),
]
DIR_ = [
    ('B4', 'Sensor e fita de LED', [
        ('VL53L3CX VIN', '3V3', 0), ('VL53L3CX GND', 'GND', 0), ('VL53L3CX SCL', 'SCL', 0),
        ('VL53L3CX SDA', 'SDA', 0), ('VL53L3CX XSHUT', 'XSHUT', 0),
        ('Fita 5 V', '5V', 1), ('Fita DIN', 'FITA', 1), ('Fita GND', 'GND', 1)]),
    ('B5', 'Módulos D4184', [
        ('Pisca esq. TRIG', 'TRIG_PE', 0), ('Pisca esq. GND', 'GND', 0),
        ('Pisca dir. TRIG', 'TRIG_PD', 1), ('Pisca dir. GND', 'GND', 1),
        ('Faróis TRIG', 'TRIG_FAROL', 0), ('Faróis GND', 'GND', 0),
        ('Luz de ré TRIG', 'TRIG_RE', 1), ('Luz de ré GND', 'GND', 1)]),
]
# T7: (nome na placa, rede)
T7_ESQ = [('3V3', '3V3'), ('GND', 'GND'), ('GPIO 13 (TCK)', 'SDA'), ('GPIO 14 (TMS)', 'SCL'), ('GPIO 5', 'FITA_ESP'),
          ('GPIO 18', 'TRIG_PE'), ('GPIO 23', 'ENA'), ('GPIO 26', 'LPWM'), ('GPIO 33', 'DIR')]
T7_DIR = [('5V', '5V_ESP'), ('GND', 'GND'), ('GPIO 22', 'BUZZER'), ('GPIO 21', 'TRIG_PD'), ('GPIO 17', 'TRIG_FAROL'),
          ('GPIO 2', 'TRIG_RE'), ('GPIO 4', 'XSHUT'), ('GPIO 15 (TDO)', 'SERVO'), ('GPIO 25', 'RPWM'),
          ('GPIO 27', 'EN_TRACAO'), ('GPIO 32', 'PUL')]
GPIO = {n: g for lado in (T7_ESQ, T7_DIR) for g, n in lado}


def folha_esquema():
    s = Svg(2400, 1500, 'Placa do mini baja: esquema elétrico',
            'ESP32 T7 V1.3 em soquete e cinco fichas Phoenix de 3,5 mm (8 vias). Nomes iguais em pontas diferentes são o mesmo fio.')
    # fichas da esquerda e da direita
    y = 150
    for cod, tit, pinos in ESQ:
        y += terminal(s, 60, y, cod, tit, pinos, 'r') + 22
    y = 150
    for cod, tit, pinos in DIR_:
        y += terminal(s, 2040, y, cod, tit, pinos, 'l') + 22

    # T7
    x0, x1, y0 = 1040, 1360, 190
    linhas = 11
    h = 70 + 40 * linhas
    s.r(x0, y0, x1 - x0, h, '#17181b', GRAF, 10, 2)
    s.t((x0 + x1) / 2, y0 + 38, 'ESP32 TTGO T7 V1.3', 21, '#ffffff', 'middle', 700)
    s.t((x0 + x1) / 2, y0 + 62, 'no soquete da placa', 14, '#b9bdc4', 'middle')
    for i, (nome, rede) in enumerate(T7_ESQ):
        yy = y0 + 100 + 40 * i
        s.t(x0 + 14, yy + 5, nome, 14.5, '#f4f2ee', 'start', 600)
        s.c(x0, yy, 6, '#d9b45a', '#6d5a2b', 1.5)
        pino(s, x0, yy, rede, 'l')
    for i, (nome, rede) in enumerate(T7_DIR):
        yy = y0 + 100 + 40 * i
        s.t(x1 - 14, yy + 5, nome, 14.5, '#f4f2ee', 'end', 600)
        s.c(x1, yy, 6, '#d9b45a', '#6d5a2b', 1.5)
        pino(s, x1, yy, rede, 'r')

    # circuitos da placa
    def caixa(x, y, w, h, titulo):
        s.r(x, y, w, h, 'none', CINZA, 8, 1.6, extra='stroke-dasharray="7 5"')
        s.t(x + 16, y + 28, titulo, 17, TINTA, peso=700)

    caixa(520, 880, 470, 360, '5 V da ESP e capacitores')
    pino(s, 600, 960, '5V', 'l')
    diodo_h(s, 600, 960, 'D1', '1N5819')
    pino(s, 684, 960, '5V_ESP', 'r')
    capacitor_v(s, 640, 1070, 'C1', '1000 µF 10 V')
    pino(s, 640, 1070, '5V', 'u')
    pino(s, 640, 1140, 'GND', 'd')
    capacitor_v(s, 810, 1070, 'C2', '470 µF 10 V')
    pino(s, 810, 1070, '5V', 'u')
    pino(s, 810, 1140, 'GND', 'd')
    s.t(540, 1218, 'D1 impede o USB de alimentar o carro (fita, servo).', 13, '#4a4e55')

    caixa(1020, 880, 500, 360, 'Buzzer com BC547')
    pino(s, 1136, 1050, 'BUZZER', 'l')
    resistor_h(s, 1136, 1050, '1 kΩ', 'R3')
    s.l(1220, 1050, 1272, 1050)
    s.c(1220, 1050, 4, GRAF, GRAF, 1)
    s.l(1220, 1050, 1220, 1066)
    resistor_v(s, 1220, 1066, '10 kΩ', 'R4')
    pino(s, 1220, 1150, 'GND', 'd')
    npn(s, 1320, 1050, 'Q1', 'BC547')
    pino(s, 1334, 1000, 'BZ_NEG', 'u')
    pino(s, 1334, 1100, 'GND', 'd')
    diodo_v(s, 1440, 1000, 'D2', '1N4148')
    pino(s, 1440, 1000, '+12V', 'u')
    pino(s, 1440, 1072, 'BZ_NEG', 'd')
    s.t(1040, 1222, 'D2 protege o transistor quando o buzzer desliga.', 13, '#4a4e55')

    caixa(1530, 880, 540, 360, 'Resistores nos pinos da ESP')
    pino(s, 1690, 960, 'FITA_ESP', 'l')
    resistor_h(s, 1690, 960, '330 Ω', 'R1')
    pino(s, 1774, 960, 'FITA', 'r')
    pino(s, 1690, 1050, 'EN_TRACAO', 'l')
    resistor_h(s, 1690, 1050, '10 kΩ', 'R2')
    pino(s, 1774, 1050, 'GND', 'r')
    pino(s, 1690, 1140, 'TRIG_RE', 'l')
    resistor_h(s, 1690, 1140, '10 kΩ, só se precisar', 'R5', tracejado=True)
    pino(s, 1774, 1140, 'GND', 'r')
    s.t(1550, 1216, 'R5 (tracejado): monte só se a ESP não gravar com o módulo ligado.', 13, '#4a4e55')

    # notas
    s.r(520, 1262, 1550, 190, '#fff7e6', '#e0b25a', 8, 1.6)
    s.t(538, 1290, 'O que decidir no desenho da placa', 17, TINTA, peso=700)
    s.t(538, 1316,
        '1. A T7 tem duas fileiras de pinos de cada lado (quatro fileiras de 10 furos). Meça a distância entre as fileiras internas\n'
        '    e use quatro tiras fêmea de 10 pinos. Os nomes dos pinos estão em pinagem_T7_V1.3.jpg.\n'
        '2. Cada ficha B1 a B5 tem 8 vias e usa quatro machos AK 1550/02 lado a lado. As fichas são iguais e encaixam em qualquer\n'
        '    lugar: escreva B1 a B5 na serigrafia e marque cada ficha. Só a B1 tem 12 V.\n'
        '3. GND em todo o cobre livre, nas duas faces. Trilhas de +12 V e 5 V com pelo menos 1 mm. Sinais com 0,4 mm.\n'
        '4. GPIO 2, 5 e 15 são pinos de boot. O servo (GPIO 15) e a fita (GPIO 5) só funcionam depois que a ESP liga.',
        14.5, '#3a3d44')
    return s


def folha_lista():
    s = Svg(2400, 1300, 'Placa do mini baja: bornes e peças', 'Cada linha diz onde ligar o fio na ficha e em qual GPIO da T7 ele chega.')

    def tabela(x, y, titulo, blocos):
        s.t(x, y, titulo, 19, TINTA, peso=700)
        y += 14
        for cod, tit, pinos in blocos:
            s.r(x, y, 560, 28, GRAF, GRAF, 4)
            s.t(x + 10, y + 20, f'{cod}  {tit}', 14.5, '#ffffff', peso=700)
            y += 28
            for i, (rot, rede, grp) in enumerate(pinos):
                s.r(x, y, 560, 27, CLARO if i % 2 == 0 else '#efede7', '#d5d3cc', 0, 1)
                s.t(x + 10, y + 19, f'{i + 1}', 13, CINZA, peso=700)
                s.t(x + 36, y + 19, rot, 14)
                s.t(x + 300, y + 19, rede, 14, cor_rede(rede), peso=700)
                g = GPIO.get(rede, '')
                if rede == 'FITA':
                    g = 'GPIO 5, com 330 Ω'
                if rede == 'BZ_NEG':
                    g = 'pelo BC547 (GPIO 22)'
                if rede == 'BUZZER':
                    g = 'GPIO 22'
                s.t(x + 548, y + 19, g, 13.5, '#4a4e55', 'end')
                y += 27
            y += 14
        return y

    tabela(40, 150, 'Fichas B1 a B3', ESQ)
    tabela(660, 150, 'Fichas B4 e B5', DIR_)

    x, y = 1280, 150
    s.t(x, y, 'Peças', 19, TINTA, peso=700)
    pecas = [
        ('T7 V1.3', 'a placa que você já usa', '1'),
        ('Tira fêmea 10 pinos, 2,54 mm', 'soquete da T7, quatro fileiras', '4'),
        ('Ficha fêmea 8 vias, 3,5 mm (STL 1550/08G)', 'B1 a B5, com parafusos', '5'),
        ('Macho 2 vias, 3,5 mm (AK 1550/02)', 'quatro de lado a lado para cada ficha', '20'),
        ('Resistor 330 Ω 1/4 W', 'R1, fita', '1'),
        ('Resistor 10 kΩ 1/4 W', 'R2, R4, e R5 (opcional)', '2 ou 3'),
        ('Resistor 1 kΩ 1/4 W', 'R3, base do BC547', '1'),
        ('Capacitor 1000 µF 10 V ou mais', 'C1, eletrolítico', '1'),
        ('Capacitor 470 µF 10 V ou mais', 'C2, eletrolítico', '1'),
        ('Diodo 1N5819 (Schottky)', 'D1, 5 V da ESP', '1'),
        ('Diodo 1N4148', 'D2, buzzer', '1'),
        ('Transistor BC547', 'Q1, buzzer', '1'),
    ]
    y += 14
    s.r(x, y, 1080, 28, GRAF, GRAF, 4)
    for xx, tx in ((x + 10, 'Peça'), (x + 420, 'Onde'), (x + 1070, 'Qtd')):
        s.t(xx, y + 20, tx, 14, '#ffffff', 'end' if tx == 'Qtd' else 'start', 700)
    y += 28
    for i, (nome, onde, q) in enumerate(pecas):
        s.r(x, y, 1080, 27, CLARO if i % 2 == 0 else '#efede7', '#d5d3cc', 0, 1)
        s.t(x + 10, y + 19, nome, 14)
        s.t(x + 420, y + 19, onde, 14, '#4a4e55')
        s.t(x + 1070, y + 19, q, 14, TINTA, 'end', 700)
        y += 27

    y += 36
    s.r(x, y, 1080, 250, '#fff7e6', '#e0b25a', 8, 1.6)
    s.t(x + 18, y + 30, 'Como ligar na placa', 17, TINTA, peso=700)
    s.t(x + 18, y + 58,
        '12 V: a placa só usa para o buzzer. Ponha o fusível de 1 A antes do pino 1 da B1.\n'
        '5 V: o LM2596 liga nos pinos 3 e 4 da B1. O mesmo 5 V segue para a fita (B4) e para o servo (B2).\n'
        'A ESP recebe o 5 V pelo diodo D1. Ligar o USB com o carro desligado só alimenta a ESP.\n'
        'Direção: PUL+, DIR+ e ENA+ nos três primeiros pinos da B3. O quarto pino junta PUL−, DIR− e ENA− no GND.\n'
        'Tração: R_EN e L_EN do HW-039 vão juntos no pino 3 da B2 (o R2 mantém a ponte desligada enquanto a ESP liga).\n'
        'Módulos D4184: cada um usa dois fios na placa (TRIG e GND), na B5. O 12 V deles continua vindo do fusível, fora da placa.',
        14.5, '#3a3d44')
    return s


def renderiza(svgs):
    exe = glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))
    for caminho in svgs:
        c = open(caminho).read()
        w = int(c.split('width="')[1].split('"')[0])
        h = int(c.split('height="')[1].split('"')[0])
        subprocess.run([exe[-1], '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1.5',
                        f'--window-size={w},{h}', f'--screenshot={caminho[:-4]}.png', 'file://' + caminho],
                       check=True, capture_output=True)


if __name__ == '__main__':
    a = folha_esquema().salvar('pcb_1_esquema')
    b = folha_lista().salvar('pcb_2_lista')
    renderiza([a, b])
    print('ok')
