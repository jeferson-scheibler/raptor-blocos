# Desenhos de montagem do mini baja, com as placas parecidas com as reais.
# Gera SVG e converte para PNG com o Chromium (playwright).
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = "DejaVu Sans, Liberation Sans, Arial, sans-serif"

# cores de fio (como fios de verdade)
VERMELHO, PRETO, LARANJA = '#d42b23', '#1c1c1e', '#f08a12'
AMARELO, VERDE, AZUL, BRANCO = '#f2c40f', '#2e9e48', '#2563c9', '#f4f4f2'
ROXO, CINZA, MARROM, ROSA = '#8a3fbf', '#8d9299', '#7a4a24', '#e66aa6'


def escurece(c, f=0.55):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % (int(r * f), int(g * f), int(b * f))


class Folha:
    def __init__(self, w, h, titulo, sub=''):
        self.w, self.h = w, h
        self.pecas, self.fios, self.topo = [], [], []
        self.t(40, 62, titulo, 38, '#1d1f23', peso=700, camada=self.topo)
        if sub:
            self.t(40, 100, sub, 19, '#4a4e55', camada=self.topo)

    # ---- primitivas
    def t(self, x, y, s, tam=14, cor='#1d1f23', ancora='start', peso=400, camada=None, rot=0):
        camada = self.pecas if camada is None else camada
        tr = f' transform="rotate({rot} {x} {y})"' if rot else ''
        linhas = s.split('\n')
        for i, l in enumerate(linhas):
            l = l.replace('&', '&amp;').replace('<', '&lt;')
            camada.append(f'<text x="{x}" y="{y + i * tam * 1.25}" font-size="{tam}" fill="{cor}" '
                          f'text-anchor="{ancora}" font-weight="{peso}" font-family="{FONTE}"{tr}>{l}</text>')

    def r(self, x, y, w, h, cor, borda='none', rx=0, sw=1.5, camada=None, extra=''):
        camada = self.pecas if camada is None else camada
        camada.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{cor}" '
                      f'stroke="{borda}" stroke-width="{sw}" {extra}/>')

    def c(self, x, y, raio, cor, borda='none', sw=1.5, camada=None):
        camada = self.pecas if camada is None else camada
        camada.append(f'<circle cx="{x}" cy="{y}" r="{raio}" fill="{cor}" stroke="{borda}" stroke-width="{sw}"/>')

    def raw(self, s, camada=None):
        (self.pecas if camada is None else camada).append(s)

    def etiqueta(self, x, y, s, cor='#1d1f23', fundo='#ffffff', tam=15, ancora='start'):
        """Texto com fundo, para ficar legivel por cima dos fios."""
        w = len(s) * tam * 0.62 + 12
        x0 = x if ancora == 'start' else (x - w if ancora == 'end' else x - w / 2)
        self.r(x0, y - tam * 0.95, w, tam * 1.35, fundo, '#c9ccd1', 4, 1, camada=self.topo)
        self.t(x0 + 6, y, s, tam, cor, peso=700, camada=self.topo)

    def fio(self, pts, cor, w=6, raio=12, ponta=True, tracejado=False):
        d = caminho(pts, raio)
        borda = escurece(cor, 0.6) if cor != PRETO else '#000000'
        if cor == BRANCO:
            borda = '#9aa0a6'
        das = ' stroke-dasharray="14 9"' if tracejado else ''
        self.fios.append(f'<path d="{d}" fill="none" stroke="{borda}" stroke-width="{w + 2.5}" '
                         f'stroke-linecap="round" stroke-linejoin="round"{das}/>')
        self.fios.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{w}" '
                         f'stroke-linecap="round" stroke-linejoin="round"{das}/>')
        self.fios.append(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-opacity="0.28" '
                         f'stroke-width="{max(1.2, w / 3.5)}" stroke-linecap="round" stroke-linejoin="round"{das}/>')
        if ponta:
            for p in (pts[0], pts[-1]):
                self.c(p[0], p[1], w * 0.55 + 1.5, '#c8a85a', '#6d5a2b', 1.2, camada=self.topo)

    def emenda(self, x, y, cor):
        self.c(x, y, 7, cor, escurece(cor, 0.5), 2, camada=self.topo)

    def salvar(self, nome):
        corpo = '\n'.join(self.pecas + self.fios + self.topo)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}">'
               f'<rect width="100%" height="100%" fill="#eceae5"/>'
               f'<defs><pattern id="pontos" width="24" height="24" patternUnits="userSpaceOnUse">'
               f'<circle cx="2" cy="2" r="1.2" fill="#d6d3cc"/></pattern></defs>'
               f'<rect width="100%" height="100%" fill="url(#pontos)"/>{corpo}</svg>')
        open(os.path.join(AQUI, nome + '.svg'), 'w').write(svg)
        return os.path.join(AQUI, nome + '.svg')


def caminho(pts, raio):
    if len(pts) == 2:
        return f'M{pts[0][0]},{pts[0][1]} L{pts[1][0]},{pts[1][1]}'
    d = f'M{pts[0][0]},{pts[0][1]}'
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        a = math.hypot(x1 - x0, y1 - y0)
        b = math.hypot(x2 - x1, y2 - y1)
        rr = min(raio, a / 2, b / 2)
        p = (x1 - (x1 - x0) / a * rr, y1 - (y1 - y0) / a * rr) if a else (x1, y1)
        q = (x1 + (x2 - x1) / b * rr, y1 + (y2 - y1) / b * rr) if b else (x1, y1)
        d += f' L{p[0]:.1f},{p[1]:.1f} Q{x1},{y1} {q[0]:.1f},{q[1]:.1f}'
    d += f' L{pts[-1][0]},{pts[-1][1]}'
    return d


# ------------------------------------------------------------------ pecas
def furo(f, x, y, rotulo=None, lado='baixo', tam=13, cor_txt='#ffffff', anel='#d9b45a'):
    f.c(x, y, 8, anel, '#8a6d2c', 1.2)
    f.c(x, y, 3.6, '#1a1a1a')
    if rotulo:
        dx, dy, anc = {'baixo': (0, 26, 'middle'), 'cima': (0, -15, 'middle'),
                       'esq': (-14, 5, 'end'), 'dir': (14, 5, 'start')}[lado]
        f.t(x + dx, y + dy, rotulo, tam, cor_txt, anc, 700)
    return (x, y)


def borne(f, x, y, n, passo=34, vertical=False, cor='#2f8f5b'):
    """Borne de parafuso com n posicoes. Devolve o centro de cada parafuso."""
    if vertical:
        f.r(x - 18, y - 18, 36, passo * (n - 1) + 36, cor, escurece(cor, 0.6), 4, 1.5)
    else:
        f.r(x - 18, y - 18, passo * (n - 1) + 36, 36, cor, escurece(cor, 0.6), 4, 1.5)
    pts = []
    for i in range(n):
        px, py = (x, y + i * passo) if vertical else (x + i * passo, y)
        f.c(px, py, 11, '#c9ccd1', '#6c7178', 1.5)
        f.raw(f'<line x1="{px - 7}" y1="{py + 7}" x2="{px + 7}" y2="{py - 7}" stroke="#5b6067" stroke-width="2.5"/>')
        pts.append((px, py))
    return pts


def esp32(f, x, y, s=16, uso=()):
    """TTGO T7 V1.3 vista de cima, com os pinos nas posicoes reais."""
    w, h = 31 * s, 39 * s
    f.r(x + 18 * s, y + h - 4 * s, 8 * s, 5.6 * s, '#c5c8cc', '#7b8088', 6, 2)        # USB
    f.r(x, y, w, h, '#16181b', '#000000', 22, 2)
    f.raw(f'<path d="M{x + 7 * s},{y + 5.4 * s} v{-3.6 * s} h{2 * s} v{2.6 * s} h{1.4 * s} v{-2.6 * s} '
          f'h{2 * s} v{2.6 * s} h{1.4 * s} v{-2.6 * s} h{2 * s} v{2.6 * s} h{1.4 * s} v{-2.6 * s} h{1.8 * s} v{3.6 * s}" '
          f'fill="none" stroke="#c8a24a" stroke-width="{0.55 * s}"/>')                 # antena
    f.c(x + 28.2 * s, y + 3.6 * s, 1.2 * s, '#c8a24a', '#7a6630', 1.5)                    # conector da antena
    f.c(x + 28.2 * s, y + 3.6 * s, 0.45 * s, '#e7e2d3')
    f.r(x + 12.2 * s, y + 9.8 * s, 8.6 * s, 8.6 * s, '#2a2d31', '#45494f', 3, 1.5)        # ESP32
    f.t(x + 16.5 * s, y + 14.6 * s, 'ESP32', 0.95 * s, '#9aa0a6', 'middle', 700)
    f.r(x + 13 * s, y + 21 * s, 7 * s, 5 * s, '#25282c', '#3d4146', 2, 1.2)               # memoria
    f.c(x + 2.4 * s, y + 2.4 * s, 1.2 * s, '#e9e4d6', '#c8a24a', 0.6 * s)                 # furos
    f.c(x + 28.6 * s, y + 35.8 * s, 1.2 * s, '#e9e4d6', '#c8a24a', 0.6 * s)
    f.r(x + 0.4 * s, y + 34 * s, 7.5 * s, 3.4 * s, '#b9bdc2', '#6e737a', 2, 1.5)          # chave liga
    f.r(x + 2.4 * s, y + 34.6 * s, 2.6 * s, 2.2 * s, '#ece9e1', '#6e737a', 1, 1)
    f.t(x + 15.5 * s, y + 31.5 * s, 'T7 V1.3', 1.05 * s, '#e9e4d6', 'middle', 700)
    col = {'Lf': 1.65, 'Ld': 4.2, 'Rd': 27.2, 'Rf': 29.8}
    nomes = {
        'Lf': ['GND', 'NC', 'VN', '35', '33', '34', 'TMS', 'NC', 'SD2', 'CMD'],
        'Ld': ['RST', 'VP', '26', '18', '19', '23', '5', '3V3', 'TCK', 'SD3'],
        'Rd': ['TXD', 'RXD', '22', '21', '17', '16', 'GND', '5V', 'TDO', 'SD0'],
        'Rf': ['GND', '27', '25', '32', 'TDI', '4', '0', '2', 'SD1', 'CLK'],
    }
    pinos = {}
    for c, lista in nomes.items():
        for i, n in enumerate(lista):
            px, py = x + col[c] * s, y + (7.3 + 2.54 * i) * s
            usado = n in uso or f'{n}@{c}' in uso
            f.c(px, py, 0.62 * s, '#e0bd62' if usado else '#b59a55', '#6d5a2b', 1.2)
            f.c(px, py, 0.27 * s, '#111')
            lado = -1 if c in ('Lf', 'Rd') else 1
            # nome impresso, como na placa, entre os furos
            f.t(px + (0.0 if True else 0), py - 0.9 * s, n, 0.62 * s, '#ece8dc', 'middle', 700)
            pinos[f'{n}@{c}'] = (px, py)
            pinos.setdefault(n, (px, py))
    return pinos


def hw039(f, x, y):
    """HW-039 / IBT-2: conector de 8 pinos a esquerda, bornes a direita."""
    w, h = 330, 300
    f.r(x, y, w, h, '#a3261f', '#5e130f', 12, 2)
    f.r(x + 70, y + 20, 190, 260, '#b9bec4', '#80868d', 8, 2)        # dissipador
    for i in range(9):
        f.r(x + 80 + i * 20.5, y + 30, 10, 240, '#d3d7db', '#9aa0a6', 3, 1)
    f.t(x + 165, y + h + 30, 'HW-039 (BTS7960)', 20, '#1d1f23', 'middle', 700)
    nomes = ['RPWM', 'LPWM', 'R_EN', 'L_EN', 'R_IS', 'L_IS', 'VCC', 'GND']
    pinos = {}
    f.r(x + 14, y + 30, 26, 8 * 30, '#1f1f22', '#000', 3, 1)
    for i, n in enumerate(nomes):
        px, py = x + 27, y + 45 + i * 30
        f.r(px - 6, py - 6, 12, 12, '#d6b45c', '#7a6630', 2, 1)
        f.t(px + 22, py + 5, n, 13, '#ffffff', 'start', 700)
        pinos[n] = (px, py)
    b = borne(f, x + w - 30, y + 70, 4, 52, vertical=True, cor='#2a6fc0')
    for n, p in zip(['B+', 'B−', 'M+', 'M−'], b):
        f.t(p[0] - 26, p[1] + 6, n, 17, '#ffffff', 'end', 700)
    pinos.update({'B+': b[0], 'B-': b[1], 'M+': b[2], 'M-': b[3]})
    return pinos


def tb6612(f, x, y):
    """Modulo TB6612FNG comum: fileira de potencia em cima, de sinais embaixo."""
    w, h = 300, 150
    f.r(x, y, w, h, '#b0242a', '#5e1215', 10, 2)
    f.r(x + 118, y + 52, 64, 46, '#1d1e21', '#000', 3, 1)
    f.t(x + 150, y + 80, 'TB6612', 12, '#8e939a', 'middle', 700)
    cima = ['VM', 'VCC', 'GND', 'AO1', 'AO2', 'BO2', 'BO1', 'GND']
    baixo = ['PWMA', 'AIN2', 'AIN1', 'STBY', 'BIN1', 'BIN2', 'PWMB', 'GND']
    pinos = {}
    for i, (a, b) in enumerate(zip(cima, baixo)):
        px = x + 28 + i * 35
        furo(f, px, y + 22, a, 'baixo', 11)
        furo(f, px, y + h - 22, b, 'cima', 11)
        pinos.setdefault(a, (px, y + 22))
        pinos.setdefault(b, (px, y + h - 22))
    pinos['GND2'] = (x + 28 + 7 * 35, y + h - 22)
    f.t(x + w / 2, y - 14, 'TB6612FNG (direção)', 20, '#1d1f23', 'middle', 700)
    return pinos


def d4184(f, x, y, titulo, cima=False, espelho=False):
    """D4184 visto de cima: bornes de forca em cima, sinal embaixo.
    espelho: placa girada, com OUT a direita."""
    w, h = 130, 250
    f.r(x, y, w, h, '#1f6fb3', '#0f3d63', 10, 2)
    f.c(x + 18, y + h - 18, 9, '#eceae5', '#c8a24a', 4)
    f.c(x + w - 18, y + h - 18, 9, '#eceae5', '#c8a24a', 4)
    f.r(x + 40, y + 120, 50, 40, '#1c1c1e', '#000', 3, 1)
    f.t(x + 65, y + 145, 'D4184', 11, '#8e939a', 'middle', 700)
    esq = borne(f, x + 32, y + 32, 2, 50, vertical=True)
    dir_ = borne(f, x + w - 32, y + 32, 2, 50, vertical=True)
    f.t(x + 32, y - 8, 'VIN' if espelho else 'OUT', 13, '#1d1f23', 'middle', 700)
    f.t(x + w - 32, y - 8, 'OUT' if espelho else 'VIN', 13, '#1d1f23', 'middle', 700)
    xs = x + w - 58 if espelho else x + 58
    f.t(xs, y + 38, '+', 18, '#ffffff', 'middle', 700)
    f.t(xs, y + 88, '−', 18, '#ffffff', 'middle', 700)
    if espelho:
        esq, dir_ = dir_, esq
    trig = furo(f, x + 45, y + 205, 'TRIG', 'cima', 11)
    gnd = furo(f, x + 85, y + 205, 'GND', 'cima', 11)
    f.t(x + w / 2, y - 32 if cima else y + h + 28, titulo, 18, '#1d1f23', 'middle', 700)
    return {'OUT+': esq[0], 'OUT-': esq[1], 'VIN+': dir_[0], 'VIN-': dir_[1], 'TRIG': trig, 'GND': gnd}


def lm2596(f, x, y, titulo_cima=False):
    """LM2596 HW-411 visto de cima, entrada a esquerda."""
    w, h = 260, 128
    f.r(x, y, w, h, '#1f5fa8', '#0f3462', 10, 2)
    f.c(x + 88, y + 64, 30, '#2a2c30', '#000', 2)                # indutor
    f.c(x + 88, y + 64, 18, '#3b3e43')
    f.c(x + 150, y + 36, 17, '#1d1d20', '#555', 2)              # capacitores
    f.c(x + 150, y + 92, 17, '#1d1d20', '#555', 2)
    f.r(x + 186, y + 50, 30, 30, '#3d8de0', '#1a4f8c', 3, 1.5)  # trimpot
    f.c(x + 201, y + 65, 6, '#d9b45a')
    pinos = {'IN+': (x + 20, y + 22), 'IN-': (x + 20, y + h - 22),
             'OUT+': (x + w - 20, y + 22), 'OUT-': (x + w - 20, y + h - 22)}
    for n, (px, py) in pinos.items():
        f.r(px - 11, py - 11, 22, 22, '#d6d9dd', '#7b8088', 3, 1.5)
        f.c(px, py, 4, '#7b8088')
        dx = 18 if n.startswith('IN') else -18
        f.t(px + dx, py + 5, n.replace('-', '−'), 13, '#ffffff', 'start' if dx > 0 else 'end', 700)
    f.t(x + w / 2, y - 14 if titulo_cima else y + h + 28, 'LM2596 (ajustado em 5,0 V)', 18, '#1d1f23', 'middle', 700)
    return pinos


def vl53(f, x, y):
    w, h = 210, 120
    f.r(x, y, w, h, '#5a2a86', '#2f1548', 10, 2)
    f.r(x + 80, y + 18, 50, 30, '#111', '#000', 3, 1)
    f.c(x + 95, y + 33, 6, '#3a3a3a')
    f.c(x + 115, y + 33, 6, '#3a3a3a')
    nomes = ['VIN', 'GND', 'SCL', 'SDA', 'GPIO1', 'XSHUT']
    pinos = {}
    for i, n in enumerate(nomes):
        px = x + 22 + i * 33
        furo(f, px, y + h - 20, n, 'cima', 10)
        pinos[n] = (px, y + h - 20)
    f.t(x + w / 2, y - 14, 'Sensor VL53L3CX', 20, '#1d1f23', 'middle', 700)
    return pinos


def resistor(f, x, y, valor, vertical=True):
    """Resistor de 4 faixas. (x, y) e o centro. Devolve as duas pontas."""
    faixas = {'10k': ['#7a4a24', '#111', '#f08a12', '#c9a227'],
              '1k': ['#7a4a24', '#111', '#d42b23', '#c9a227'],
              '330': ['#f08a12', '#f08a12', '#7a4a24', '#c9a227'],
              '18': ['#7a4a24', '#8c8f94', '#111', '#c9a227']}[valor]
    if vertical:
        a, b = (x, y - 48), (x, y + 48)
        f.raw(f'<line x1="{x}" y1="{y - 48}" x2="{x}" y2="{y + 48}" stroke="#9aa0a6" stroke-width="3"/>')
        f.r(x - 10, y - 26, 20, 52, '#e6cf9c', '#a8905a', 8, 1.5)
        for i, c in enumerate(faixas):
            f.r(x - 10, y - 18 + i * 10 + (4 if i == 3 else 0), 20, 5, c)
        f.t(x + 16, y + 5, valor.replace('k', ' kΩ'), 14, '#1d1f23', 'start', 700)
    else:
        a, b = (x - 48, y), (x + 48, y)
        f.raw(f'<line x1="{x - 48}" y1="{y}" x2="{x + 48}" y2="{y}" stroke="#9aa0a6" stroke-width="3"/>')
        f.r(x - 26, y - 10, 52, 20, '#e6cf9c', '#a8905a', 8, 1.5)
        for i, c in enumerate(faixas):
            f.r(x - 18 + i * 10 + (4 if i == 3 else 0), y - 10, 5, 20, c)
        f.t(x, y - 18, valor.replace('k', ' kΩ'), 14, '#1d1f23', 'middle', 700)
    f.c(a[0], a[1], 3, '#9aa0a6')
    f.c(b[0], b[1], 3, '#9aa0a6')
    return a, b


def bc547(f, x, y):
    """Visto de frente, lado plano com o texto. Pernas: C, B, E."""
    f.raw(f'<path d="M{x - 30},{y + 30} v-34 a30,30 0 0 1 60,0 v34 z" fill="#1b1b1d" stroke="#000" stroke-width="2"/>')
    f.t(x, y + 8, 'BC547', 12, '#c9ccd1', 'middle', 700)
    f.t(x, y + 24, 'lado plano', 9, '#8e939a', 'middle')
    pernas = {}
    for i, n in enumerate('CBE'):
        px = x - 18 + i * 18
        f.raw(f'<line x1="{px}" y1="{y + 30}" x2="{px}" y2="{y + 110}" stroke="#a9aeb4" stroke-width="3.5"/>')
        f.r(px - 7, y + 46, 14, 17, '#ffffff', '#9aa0a6', 3, 1)
        f.t(px, y + 59, n, 12, '#1d1f23', 'middle', 700)
        pernas[n] = (px, y + 110)
    return pernas


def buzzer(f, x, y):
    f.c(x, y, 46, '#1b1b1d', '#000', 2)
    f.c(x, y, 9, '#000', '#333', 1.5)
    f.t(x - 24, y - 16, '+', 20, '#ffffff', 'middle', 700)
    f.t(x + 56, y + 6, 'Buzzer', 18, '#1d1f23', 'start', 700)
    return {'+': (x - 22, y + 38), '-': (x + 22, y + 38)}


def farol_moto(f, x, y):
    """Farol de LED de moto visto de frente: fio + em cima, fio - embaixo."""
    f.c(x, y, 44, '#26282c', '#000', 2)
    f.c(x, y, 37, '#c9ccd1', '#7d828a', 2)
    f.c(x, y, 31, '#f4f2ea', '#b9bcc2', 1.5)
    for dx in (-12, 0, 12):
        f.r(x + dx - 4, y - 4, 8, 8, '#f2c40f', '#a88a10', 1.5, 1)
    f.t(x + 13, y - 50, '+', 18, '#1d1f23', 'middle', 700)
    return {'+': (x, y - 44), '-': (x, y + 44)}


def luz_re(f, x, y):
    """Sinaleiro de re 12 V: lente branca, fios + e - saindo pela direita."""
    f.r(x, y, 120, 70, '#26282c', '#000', 10, 2)
    f.r(x + 10, y + 10, 100, 50, '#f4f2ea', '#b9bcc2', 6, 1.5)
    for i in range(5):
        f.c(x + 24 + i * 18, y + 35, 5, '#ffffff', '#c9ccd1', 1.2)
    f.t(x + 132, y + 16, '+', 16, '#1d1f23', 'start', 700)
    f.t(x + 60, y + 98, 'Sinaleiro de ré', 18, '#1d1f23', 'middle', 700)
    return {'+': (x + 120, y + 20), '-': (x + 120, y + 50)}


def ws2812(f, x, y, nome):
    """Barra de 8 LEDs WS2812 5050: entrada a esquerda, saida a direita."""
    w, h = 230, 60
    f.r(x, y, w, h, '#1b1d22', '#000', 6, 2)
    for i in range(8):
        lx = x + 34 + i * 21
        f.r(lx - 8, y + 22, 16, 16, '#f4f2ea', '#9aa0a6', 2, 1)
        f.c(lx, y + 30, 4, '#f2c40f')
    pinos = {}
    for lado, px, nomes in (('e', x + 12, ['GND', 'DIN', '5V']), ('d', x + w - 12, ['GND', 'DOUT', '5V'])):
        for i, n in enumerate(nomes):
            py = y + 12 + i * 18
            f.c(px, py, 5, '#d9b45a', '#7a6630', 1.2)
            pinos[n if n in ('DIN', 'DOUT') else f'{n}_{lado}'] = (px, py)
    f.t(x + w / 2, y + h + 24, nome, 16, '#1d1f23', 'middle', 700)
    return pinos


def motor(f, x, y, nome, w=150, h=90):
    f.r(x, y, w, h, '#9ba1a8', '#5f656c', 14, 2)
    for i in range(1, 5):
        f.raw(f'<line x1="{x + i * w / 5}" y1="{y + 4}" x2="{x + i * w / 5}" y2="{y + h - 4}" stroke="#868c93" stroke-width="2"/>')
    f.r(x + w, y + h / 2 - 12, 26, 24, '#c9ccd1', '#6c7178', 3, 1.5)
    f.t(x + w / 2, y + h + 28, nome, 17, '#1d1f23', 'middle', 700)
    return {'a': (x + 6, y + 26), 'b': (x + 6, y + h - 26)}


def fita_led(f, x, y, w, nome):
    f.r(x, y, w, 30, '#f2efe6', '#b8b2a2', 4, 1.5)
    for i in range(int((w - 30) / 46)):
        f.r(x + 26 + i * 46, y + 6, 18, 18, '#ffd28a', '#d2954a', 2, 1)
    f.t(x + w / 2, y + 56, nome, 16, '#1d1f23', 'middle', 700)
    return {'+': (x + 8, y + 9), '-': (x + 8, y + 22)}


def porta_fusivel(f, x, y, valor, nota):
    """Porta-fusivel de painel visto de lado: tampa, rosca, porca e 2 terminais."""
    f.r(x, y - 22, 34, 44, '#1b1b1d', '#000', 6, 2)
    f.r(x + 34, y - 26, 10, 52, '#3a3d42', '#000', 2, 1.5)
    f.r(x + 44, y - 16, 64, 32, '#232427', '#000', 4, 1.5)
    f.r(x + 108, y - 4, 36, 8, '#c9ccd1', '#6c7178', 2, 1)      # terminal do fundo
    f.r(x + 70, y + 16, 8, 30, '#c9ccd1', '#6c7178', 2, 1)      # terminal lateral
    f.t(x + 17, y + 6, valor, 13, '#ffffff', 'middle', 700)
    f.t(x + 70, y - 34, nota, 14, '#1d1f23', 'middle', 700)
    return {'fundo': (x + 140, y), 'lateral': (x + 74, y + 42)}


def fusivel_linha(f, x, y, valor, cor_lamina='#f2c40f', w=120):
    f.r(x, y - 16, w, 32, '#1b1b1d', '#000', 14, 2)
    f.r(x + w / 2 - 18, y - 24, 36, 18, cor_lamina, escurece(cor_lamina, 0.6), 3, 1.5)
    f.t(x + w / 2, y + 7, valor, 14, '#ffffff', 'middle', 700)
    return {'a': (x, y), 'b': (x + w, y)}


def botao(f, x, y):
    f.r(x, y, 70, 110, '#1b1b1d', '#000', 6, 2)
    f.r(x + 10, y + 10, 50, 90, '#2b2c30', '#000', 4, 1.5)
    f.t(x + 35, y + 40, 'I', 22, '#ffffff', 'middle', 700)
    f.t(x + 35, y + 85, 'O', 20, '#ffffff', 'middle', 700)
    pinos = {}
    for i, (n, cor) in enumerate([('topo', '#c9ccd1'), ('meio', '#c9ccd1'), ('baixo', '#d9b45a')]):
        py = y + 22 + i * 33
        f.r(x + 70, py - 5, 34, 10, cor, '#6c7178', 2, 1)
        pinos[n] = (x + 100, py)
    f.t(x + 35, y + 140, 'Botão', 18, '#1d1f23', 'middle', 700)
    return pinos


def bateria(f, x, y):
    f.r(x, y, 260, 170, '#2a2c30', '#000', 14, 2)
    f.r(x + 18, y + 18, 224, 60, '#3a3d42', '#000', 6, 1)
    f.t(x + 130, y + 58, 'Bateria 12 V', 22, '#ffffff', 'middle', 700)
    f.r(x + 40, y - 22, 40, 24, '#c62828', '#6b1414', 4, 1.5)
    f.r(x + 180, y - 22, 40, 24, '#2b2b2b', '#000', 4, 1.5)
    f.t(x + 60, y + 120, '+', 40, '#ff6b5e', 'middle', 700)
    f.t(x + 200, y + 120, '−', 40, '#d9d9d9', 'middle', 700)
    return {'+': (x + 60, y - 12), '-': (x + 200, y - 12)}


def wago(f, x, y, n, nome):
    """Conector de emenda tipo Wago, com n entradas, em pe."""
    f.r(x, y, 46, n * 34 + 12, '#d9dcdf', '#8d9299', 6, 2)
    pts = []
    for i in range(n):
        py = y + 23 + i * 34
        f.r(x + 26, py - 12, 18, 24, '#f08a12', '#a35a07', 3, 1)
        f.c(x + 12, py, 7, '#555a60', '#2a2d31', 1)
        pts.append((x + 2, py))
    f.t(x + 23, y - 12, nome, 15, '#1d1f23', 'middle', 700)
    return pts


def encoder(f, x, y):
    f.c(x + 70, y + 70, 70, '#2d2f33', '#000', 2)
    f.c(x + 70, y + 70, 20, '#9ba1a8', '#5f656c', 2)
    f.t(x + 70, y + 170, 'Encoder Koyo', 18, '#1d1f23', 'middle', 700)
    f.r(x + 134, y + 58, 40, 24, '#1b1b1d', '#000', 4, 1)
    return (x + 174, y + 70)


def capacitor(f, x, y):
    f.r(x, y, 34, 56, '#24406b', '#0f203a', 6, 1.5)
    f.r(x + 24, y, 10, 56, '#c9ccd1', None, 0, 0)
    f.t(x + 17, y + 84, '470 µF', 13, '#1d1f23', 'middle', 700)
    f.raw(f'<line x1="{x + 9}" y1="{y + 56}" x2="{x + 9}" y2="{y + 70}" stroke="#9aa0a6" stroke-width="3"/>')
    f.raw(f'<line x1="{x + 27}" y1="{y + 56}" x2="{x + 27}" y2="{y + 70}" stroke="#9aa0a6" stroke-width="3"/>')
    f.t(x + 4, y + 50, '+', 14, '#ffffff', 'start', 700)
    return {'+': (x + 9, y + 70), '-': (x + 27, y + 70)}


def nota(f, x, y, linhas, w=520, cor='#fff7e6', borda='#e0b25a', tam=16):
    h = len(linhas.split('\n')) * tam * 1.3 + 22
    f.r(x, y, w, h, cor, borda, 8, 2, camada=f.topo)
    f.t(x + 14, y + 28, linhas, tam, '#1d1f23', camada=f.topo)


def legenda(f, x, y, itens):
    for i, (cor, txt) in enumerate(itens):
        f.fio([(x, y + i * 30), (x + 50, y + i * 30)], cor, 7, ponta=False)
        f.t(x + 64, y + i * 30 + 6, txt, 16, '#1d1f23', camada=f.topo)


# ------------------------------------------------------------------ folha 1
def folha_energia():
    f = Folha(2300, 1500, 'Mini baja: montagem da alimentação',
              'Faça tudo com a bateria desconectada. Siga sempre os nomes impressos nas placas.')
    legenda(f, 1760, 40, [(VERMELHO, '+12 V'), (LARANJA, '+5 V'), (PRETO, 'negativo')])

    bat = bateria(f, 60, 1250)
    f20 = fusivel_linha(f, 40, 1100, '20 A')
    f.t(100, 1068, 'fusível principal, junto da bateria', 15, '#1d1f23', 'middle', 700)
    wp = wago(f, 300, 380, 5, 'emenda +12 V')
    wn = wago(f, 420, 1060, 5, 'emenda negativo 1')
    wn2 = wago(f, 1080, 1270, 5, 'emenda negativo 2')

    # bateria -> fusivel -> emenda +
    f.fio([bat['+'], (bat['+'][0], 1180), (30, 1180), (30, 1100), f20['a']], VERMELHO, 8)
    f.fio([f20['b'], (220, 1100), (220, wp[0][1]), wp[0]], VERMELHO, 8)
    f.fio([bat['-'], (bat['-'][0], 1200), (380, 1200), (380, wn[0][1]), wn[0]], PRETO, 8)

    # tracao
    hw = hw039(f, 1430, 150)
    mt = motor(f, 1980, 230, 'Motor de tração', 170, 120)
    f.fio([wp[1], (250, wp[1][1]), (250, 300), (1720, 300), (1720, hw['B+'][1]), hw['B+']], VERMELHO, 9)
    f.etiqueta(700, 290, 'fio grosso (4 mm²), sem passar pelo botão', VERMELHO, tam=15)
    f.fio([hw['B-'], (1830, hw['B-'][1]), (1830, 520), (400, 520), (400, wn[1][1]), wn[1]], PRETO, 9)
    f.fio([hw['M+'], (1950, hw['M+'][1]), (1950, mt['a'][1]), mt['a']], CINZA, 8)
    f.fio([hw['M-'], (1965, hw['M-'][1]), (1965, mt['b'][1]), mt['b']], CINZA, 8)

    # ramal 2 A: porta-fusivel 1 -> botao -> LM2596 -> ESP
    pf1 = porta_fusivel(f, 520, 640, '2 A', 'porta-fusível 1')
    bt = botao(f, 790, 590)
    lm = lm2596(f, 1090, 600)
    f.fio([wp[2], (270, wp[2][1]), (270, 640), (500, 640), (500, pf1['fundo'][1] + 60),
           (pf1['fundo'][0], pf1['fundo'][1] + 60), pf1['fundo']], VERMELHO, 6)
    f.fio([pf1['lateral'], (pf1['lateral'][0], 740), (760, 740), (760, bt['topo'][1] - 40),
           (bt['topo'][0] + 30, bt['topo'][1] - 40), (bt['topo'][0] + 30, bt['topo'][1]), bt['topo']], VERMELHO, 6)
    f.fio([bt['meio'], (1000, bt['meio'][1]), (1000, lm['IN+'][1]), lm['IN+']], VERMELHO, 6)
    f.etiqueta(860, 760, 'pinos do botão: confirme com o multímetro', '#8a1c14', tam=14, ancora='middle')
    f.fio([lm['IN-'], (1060, lm['IN-'][1]), (1060, 1000), (440, 1000), (440, wn[2][1]), wn[2]], PRETO, 6)

    es = esp32(f, 1520, 560, 9, uso=('5V', 'GND@Rd'))
    f.t(1520 + 31 * 4.5, 560 - 18, 'ESP32 TTGO T7', 18, '#1d1f23', 'middle', 700)
    f.fio([lm['OUT+'], (1440, lm['OUT+'][1]), (1440, 540), (es['5V'][0] - 40, 540),
           (es['5V'][0] - 40, es['5V'][1]), es['5V']], LARANJA, 6)
    f.fio([lm['OUT-'], (1460, lm['OUT-'][1]), (1460, 920), (es['GND@Rd'][0] - 22, 920),
           (es['GND@Rd'][0] - 22, es['GND@Rd'][1]), es['GND@Rd']], PRETO, 6)
    f.etiqueta(1450, 965, 'OUT+ no pino 5V, OUT− no GND ao lado', tam=14)

    # encoder: marrom depois do botao
    en = encoder(f, 1980, 640)
    f.fio([(1000, bt['meio'][1]), (1000, 860), (1900, 860), (1900, en[1] + 0), (en[0] + 0, en[1])],
          MARROM, 5)
    f.emenda(1000, bt['meio'][1], VERMELHO)
    f.etiqueta(1700, 850, 'marrom (+12 V)', MARROM, tam=14)
    f.fio([(en[0], en[1] + 10), (2200, en[1] + 10), (2200, 1440), (1060, 1440),
           (1060, wn2[1][1]), wn2[1]], AZUL, 5)
    f.etiqueta(1700, 1430, 'azul (0 V) e malha do cabo', AZUL, tam=14)

    # ramal 1 A: TB6612
    pf2 = porta_fusivel(f, 520, 940, '1 A', 'porta-fusível 2')
    tb = tb6612(f, 760, 1090)
    cap = capacitor(f, 700, 980)
    md = motor(f, 1140, 1100, 'Motor da direção', 130, 80)
    f.fio([wp[3], (260, wp[3][1]), (260, 900), (500, 900), (500, 870), (pf2['fundo'][0], 870),
           pf2['fundo']], VERMELHO, 6)
    f.fio([pf2['lateral'], (pf2['lateral'][0], 1060), (tb['VM'][0], 1060), tb['VM']], VERMELHO, 6)
    f.fio([cap['+'], (cap['+'][0], 1060)], VERMELHO, 3, ponta=False)
    f.fio([cap['-'], (cap['-'][0], 1075), (tb['GND'][0], 1075), tb['GND']], PRETO, 3, ponta=False)
    f.emenda(cap['+'][0], 1060, VERMELHO)
    f.fio([tb['GND'], (tb['GND'][0] + 10, 1050), (1080, 1050), (1080, 1230), (wn2[0][0] - 30, 1230),
           (wn2[0][0] - 30, wn2[0][1]), wn2[0]], PRETO, 5)
    f.fio([tb['AO1'], (tb['AO1'][0], 1046), (1120, 1046), (1120, md['a'][1]), md['a']], CINZA, 5)
    f.fio([tb['AO2'], (tb['AO2'][0], 1036), (1128, 1036), (1128, md['b'][1]), md['b']], CINZA, 5)
    f.etiqueta(780, 1300, 'VM no máximo 13,5 V', '#8a1c14', tam=14)

    # ramal 0,5 A: piscas e buzzer
    f05 = fusivel_linha(f, 560, 1390, '0,5 A', '#e66aa6', 110)
    f.t(615, 1440, 'porta-fusível de linha (fora da case)', 14, '#1d1f23', 'middle', 700)
    f.fio([wp[4], (240, wp[4][1]), (240, 1390), f05['a']], VERMELHO, 6)
    de = d4184(f, 1340, 1050, 'Pisca esquerdo')
    dd = d4184(f, 1560, 1050, 'Pisca direito')
    bz = buzzer(f, 1880, 1110)
    f.fio([f05['b'], (720, 1390), (720, 1350), (1300, 1350), (1300, 1020), (1530, 1020),
           (1530, de['VIN+'][1]), de['VIN+']], VERMELHO, 5)
    f.fio([(1530, 1020), (1750, 1020), (1750, dd['VIN+'][1]), dd['VIN+']], VERMELHO, 5)
    f.emenda(1530, 1020, VERMELHO)
    f.fio([(1750, 1020), (1858, 1020), (1858, bz['+'][1] - 70), (bz['+'][0], bz['+'][1] - 70)], VERMELHO, 4, ponta=False)
    f.emenda(1750, 1020, VERMELHO)
    f.etiqueta(1900, 1220, 'fio preto do buzzer: vai no BC547 (folha 2)', tam=13, ancora='middle')
    f.fio([bz['-'], (bz['-'][0], 1190)], PRETO, 4)
    f.fio([de['VIN-'], (1520, de['VIN-'][1]), (1520, 1330), (1280, 1330), (1280, wn2[2][1]), wn2[2]], PRETO, 5)
    f.fio([dd['VIN-'], (1740, dd['VIN-'][1]), (1740, 1340), (1270, 1340), (1270, wn2[3][1]), wn2[3]], PRETO, 5)
    f.etiqueta(1450, 1010, 'OUT+ e OUT−: fitas de LED', tam=13, ancora='middle')

    # emendas negativas ligadas entre si
    f.fio([wn[3], (390, wn[3][1]), (390, 1460), (1050, 1460), (1050, wn2[4][1]), wn2[4]], PRETO, 6)

    nota(f, 640, 160, 'O botão desliga só a ESP e o encoder.\n'
         'O HW-039 e a TB6612 continuam com 12 V.\n'
         'Para cortar tudo, desconecte a bateria.', 560, '#fdecea', '#d42b23', 17)
    return f


# ------------------------------------------------------------------ folha 2
def folha_sinais():
    f = Folha(2300, 1560, 'Mini baja: fios de sinal da ESP32',
              'ESP vista de cima, com os pinos na posição real. Os negativos de tudo ficam unidos.')
    legenda(f, 1760, 40, [(LARANJA, '3V3 da ESP'), (PRETO, 'GND')])

    uso = ('25', '26', '27', '32', '33', '23', '19', '18', '21', '22', '4', '35', '34', 'TMS', 'TCK',
           '3V3', 'GND@Lf', 'GND@Rf')
    X0, Y0, S = 880, 430, 16
    es = esp32(f, X0, Y0, S, uso)
    f.t(X0 + 31 * S / 2, Y0 - 24, 'ESP32 TTGO T7 V1.3', 22, '#1d1f23', 'middle', 700)
    esq_borda, dir_borda = X0 - 6, X0 + 31 * S + 6

    def sai(pino, lado):
        """Sai do pino para fora da placa, passando entre os furos da fileira de fora."""
        x, y = es[pino]
        interno = pino.split('@')[0] in ('26', '18', '19', '23', '5', '3V3', 'TCK', '22', '21', '5V') \
            and not pino.endswith('@Rf') and not pino.endswith('@Lf')
        if lado == 'e':
            return [(x, y), (x - 10, y + 20), (esq_borda, y + 20)] if interno else [(x, y), (esq_borda, y)]
        return [(x, y), (x + 10, y + 20), (dir_borda, y + 20)] if interno else [(x, y), (dir_borda, y)]

    def rota(pino, lado, faixa, destino, cor, extra=(), w=5):
        p = sai(pino, lado)
        y = p[-1][1]
        pts = p + [(faixa, y)] + list(extra) + [destino]
        f.fio(pts, cor, w)
        etq = f'GPIO {pino.split("@")[0]}' if pino.split('@')[0].isdigit() else pino.split('@')[0]
        nomes = {'TMS': 'GPIO 14 (TMS)', 'TCK': 'GPIO 13 (TCK)'}
        etq = nomes.get(pino.split('@')[0], etq)
        if lado == 'e':
            f.etiqueta(esq_borda - 12, y + 5, etq, cor if cor not in (BRANCO, AMARELO) else '#1d1f23', tam=13, ancora='end')
        else:
            f.etiqueta(dir_borda + 12, y + 5, etq, cor if cor not in (BRANCO, AMARELO) else '#1d1f23', tam=13)

    # trilho 3V3 e GND (pedaco de placa perfurada)
    TY = 1430
    f.r(140, TY - 40, 2020, 80, '#d8c39a', '#9c8a62', 6, 2)
    for i in range(84):
        f.c(160 + i * 24, TY - 16, 3, '#b39d70')
        f.c(160 + i * 24, TY + 16, 3, '#b39d70')
    f.raw(f'<line x1="150" y1="{TY - 16}" x2="2150" y2="{TY - 16}" stroke="#c8a24a" stroke-width="7"/>')
    f.raw(f'<line x1="150" y1="{TY + 16}" x2="2150" y2="{TY + 16}" stroke="#7b8088" stroke-width="7"/>')
    f.t(150, TY + 64, 'Trilha 3V3 (em cima) e trilha GND (embaixo), em um pedaço de placa perfurada. '
        'Também serve emenda com solda e termorretrátil.', 15, '#1d1f23', camada=f.topo)
    T33 = lambda x: (x, TY - 16)
    TG = lambda x: (x, TY + 16)

    # ESP -> trilhas
    p = sai('3V3', 'e')
    f.fio(p + [(820, p[-1][1]), (820, TY - 16)], LARANJA, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, '3V3', '#b35c00', tam=13, ancora='end')
    p = sai('GND@Lf', 'e')
    f.fio(p + [(840, p[-1][1]), (840, TY + 16)], PRETO, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, 'GND', tam=13, ancora='end')
    p = sai('GND@Rf', 'd')
    f.fio(p + [(1440, p[-1][1]), (1440, TY + 16)], PRETO, 5)
    f.etiqueta(dir_borda + 12, p[-1][1] + 5, 'GND', tam=13)

    # ---------------- HW-039 (em cima, a direita)
    hw = hw039(f, 1820, 360)
    rota('25@Rf', 'd', 1560, hw['RPWM'], AMARELO, [(1560, hw['RPWM'][1])])
    rota('27@Rf', 'd', 1540, hw['R_EN'], VERDE, [(1540, hw['R_EN'][1])])
    p = sai('26', 'e')
    f.fio(p + [(840 - 0, p[-1][1]), (840 - 0, 330), (1600, 330), (1600, hw['LPWM'][1]), hw['LPWM']], AZUL, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, 'GPIO 26', AZUL, tam=13, ancora='end')
    # jumper R_EN - L_EN e resistor para o GND do proprio modulo
    f.fio([hw['R_EN'], (hw['R_EN'][0] - 30, hw['R_EN'][1]), (hw['R_EN'][0] - 30, hw['L_EN'][1]), hw['L_EN']], VERDE, 4)
    ra, rb = resistor(f, 1760, 790, '10k')
    f.fio([hw['L_EN'], (1760, hw['L_EN'][1]), ra], VERDE, 3, ponta=False)
    f.fio([rb, (1760, 880), (1790, 880), (1790, hw['GND'][1]), hw['GND']], PRETO, 3, ponta=False)
    f.etiqueta(1650, 920, '10 kΩ de L_EN para GND', tam=13)
    f.fio([hw['VCC'], (1720, hw['VCC'][1]), (1720, 1020), (1700, 1020), (1700, TY - 16)], LARANJA, 4)
    f.fio([hw['GND'], (1740, hw['GND'][1]), (1740, 1040), (1720, 1040), (1720, TY + 16)], PRETO, 4)
    f.emenda(1700, TY - 16, LARANJA)
    f.emenda(1720, TY + 16, PRETO)

    # ---------------- TB6612 (em cima, no meio)
    tb = tb6612(f, 980, 150)
    rota('32@Rf', 'd', 1500, tb['PWMA'], ROXO, [(1500, 360), (tb['PWMA'][0], 360)])
    p = sai('33', 'e')
    f.fio(p + [(700, p[-1][1]), (700, 380), (tb['AIN1'][0], 380), tb['AIN1']], BRANCO, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, 'GPIO 33', '#1d1f23', tam=13, ancora='end')
    p = sai('23', 'e')
    f.fio(p + [(720, p[-1][1]), (720, 370), (tb['AIN2'][0], 370), tb['AIN2']], ROSA, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, 'GPIO 23', '#a8336e', tam=13, ancora='end')
    p = sai('19', 'e')
    f.fio(p + [(740, p[-1][1]), (740, 350), (tb['STBY'][0], 350), tb['STBY']], VERDE, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, 'GPIO 19', VERDE, tam=13, ancora='end')
    ra, rb = resistor(f, 1330, 250, '10k', vertical=False)
    f.fio([tb['STBY'], (tb['STBY'][0], 330), (1270, 330), (1270, 250), ra], VERDE, 3, ponta=False)
    f.fio([rb, (1400, 250), (1400, 330), (tb['GND2'][0], 330), tb['GND2']], PRETO, 3, ponta=False)
    f.etiqueta(1330, 225, '10 kΩ de STBY para GND', tam=13, ancora='middle')
    f.fio([tb['VCC'], (tb['VCC'][0], 110), (640, 110), (640, TY - 16)], LARANJA, 4)
    f.fio([tb['GND'], (tb['GND'][0], 120), (660, 120), (660, TY + 16)], PRETO, 4)
    f.emenda(640, TY - 16, LARANJA)
    f.emenda(660, TY + 16, PRETO)
    f.etiqueta(1130, 128, 'VM, AO1 e AO2: folha 1', tam=13, ancora='middle')

    # ---------------- sensor (a esquerda, em cima)
    vl = vl53(f, 160, 200)
    p = sai('TCK', 'e')
    f.fio(p + [(600, p[-1][1]), (600, 360), (vl['SDA'][0], 360), vl['SDA']], AZUL, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, 'GPIO 13 (TCK)', AZUL, tam=13, ancora='end')
    p = sai('TMS@Lf', 'e')
    f.fio(p + [(580, p[-1][1]), (580, 380), (vl['SCL'][0], 380), vl['SCL']], AMARELO, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, 'GPIO 14 (TMS)', '#1d1f23', tam=13, ancora='end')
    p = sai('4@Rf', 'd')
    f.fio(p + [(1480, p[-1][1]), (1480, 1090), (560, 1090), (560, 400), (vl['XSHUT'][0], 400), vl['XSHUT']], VERDE, 5)
    f.etiqueta(dir_borda + 12, p[-1][1] + 5, 'GPIO 4', VERDE, tam=13)
    f.fio([vl['VIN'], (vl['VIN'][0], 440), (180, 440), (180, TY - 16)], LARANJA, 4)
    f.fio([vl['GND'], (vl['GND'][0], 455), (200, 455), (200, TY + 16)], PRETO, 4)
    f.emenda(180, TY - 16, LARANJA)
    f.emenda(200, TY + 16, PRETO)
    f.etiqueta(vl['GPIO1'][0], 480, 'GPIO1: sem ligação', tam=12, ancora='middle')

    # ---------------- pisca esquerdo
    de = d4184(f, 260, 560, 'D4184 pisca esquerdo')
    p = sai('18', 'e')
    f.fio(p + [(620, p[-1][1]), (620, 860), (de['TRIG'][0], 860), de['TRIG']], LARANJA if False else ROSA, 5)
    f.etiqueta(esq_borda - 12, p[-1][1] + 5, 'GPIO 18', '#a8336e', tam=13, ancora='end')
    f.fio([de['GND'], (de['GND'][0], 880), (230, 880), (230, TY + 16)], PRETO, 4)
    f.emenda(230, TY + 16, PRETO)
    f.etiqueta(325, 545, 'bornes: folha 1', tam=12, ancora='middle')

    # ---------------- encoder (a esquerda, embaixo)
    en = encoder(f, 120, 1010)
    p = sai('34@Lf', 'e')
    f.fio(p + [(520, p[-1][1]), (520, 1070), en and (300, 1070)], PRETO, 5, tracejado=True)
    p = sai('35@Lf', 'e')
    f.fio(p + [(540, p[-1][1]), (540, 1110), (300, 1110)], BRANCO, 5, tracejado=True)
    f.etiqueta(esq_borda - 12, es['34'][1] + 5, 'GPIO 34', tam=13, ancora='end')
    f.etiqueta(esq_borda - 12, es['35'][1] + 5, 'GPIO 35', tam=13, ancora='end')
    f.fio([(en[0], en[1]), (300, 1070)], PRETO, 5, ponta=False, tracejado=True)
    f.fio([(en[0], en[1] + 6), (280, 1080), (280, 1110), (300, 1110)], BRANCO, 5, ponta=False, tracejado=True)
    ra, rb = resistor(f, 400, 1250, '10k')
    f.fio([(400, 1070), ra], PRETO, 3, ponta=False)
    f.fio([rb, (400, TY - 16)], LARANJA, 3, ponta=False)
    f.emenda(400, 1070, PRETO)
    ra, rb = resistor(f, 460, 1250, '10k')
    f.fio([(460, 1110), ra], BRANCO, 3, ponta=False)
    f.fio([rb, (460, TY - 16)], LARANJA, 3, ponta=False)
    f.emenda(460, 1110, BRANCO)
    f.etiqueta(305, 1050, 'preto (A)', tam=12)
    f.etiqueta(305, 1140, 'branco (B)', tam=12)
    f.etiqueta(160, 1210, 'laranja (Z): isolado', tam=12)
    nota(f, 60, 1250, 'Encoder (tracejado):\nsó depois do teste.\n10 kΩ de cada\nfio para 3V3.', 240,
         '#eef4fb', AZUL, 14)

    # ---------------- pisca direito e buzzer (a direita, embaixo)
    dd = d4184(f, 1600, 1080, 'D4184 pisca direito')
    rota('21', 'd', 1520, dd['TRIG'], AZUL, [(1520, 1300), (dd['TRIG'][0], 1300)])
    f.fio([dd['GND'], (dd['GND'][0], 1320), (1620, 1320), (1620, TY + 16)], PRETO, 4)
    f.emenda(1620, TY + 16, PRETO)

    bz = buzzer(f, 2120, 1000)
    q = bc547(f, 1990, 1130)
    rota('22', 'd', 1500, (1880, 1000), AMARELO, [(1500, 960), (1880, 960)])
    ra, rb = resistor(f, 1930, 1000, '1k', vertical=False)
    f.fio([rb, (q['B'][0], 1000), q['B']], AMARELO, 4, ponta=False)
    r2a, r2b = resistor(f, 1960, 1290, '10k')
    f.fio([(q['B'][0], 1150), (q['B'][0] - 2, 1210), (1960, 1220), r2a], AMARELO, 3, ponta=False)
    f.fio([r2b, (1960, TY + 16)], PRETO, 3, ponta=False)
    f.fio([q['E'], (q['E'][0], TY + 16)], PRETO, 4)
    f.fio([bz['-'], (bz['-'][0], 1070), (2060, 1070), (2060, 1235), (q['C'][0], 1235), q['C']], PRETO, 4)
    f.etiqueta(2120, 920, '+ do buzzer: +12 V (folha 1)', VERMELHO, tam=12, ancora='middle')
    f.emenda(q['E'][0], TY + 16, PRETO)
    f.emenda(1960, TY + 16, PRETO)

    nota(f, 1210, 1110, 'Nunca ligue 12 V em um pino da ESP.\n'
         'Para usar o USB, solte antes o fio\nde 5 V do LM2596.', 340, '#fdecea', '#d42b23', 14)
    return f



# ------------------------------------------------------------------ versao 2 das pecas
def hw039(f, x, y, bornes_esq=False, titulo_cima=False):
    """HW-039 / IBT-2. Conector de 8 pinos de um lado, bornes do outro."""
    w, h = 330, 300
    f.r(x, y, w, h, '#a3261f', '#5e130f', 12, 2)
    f.r(x + 70, y + 20, 190, 260, '#b9bec4', '#80868d', 8, 2)
    for i in range(9):
        f.r(x + 80 + i * 20.5, y + 30, 10, 240, '#d3d7db', '#9aa0a6', 3, 1)
    f.t(x + w / 2, y - 14 if titulo_cima else y + h + 30, 'HW-039 (BTS7960)', 20, '#1d1f23', 'middle', 700)
    nomes = ['RPWM', 'LPWM', 'R_EN', 'L_EN', 'R_IS', 'L_IS', 'VCC', 'GND']
    hx = x + w - 27 if bornes_esq else x + 27
    bx = x + 30 if bornes_esq else x + w - 30
    pinos = {}
    f.r(hx - 13, y + 30, 26, 8 * 30, '#1f1f22', '#000', 3, 1)
    for i, n in enumerate(nomes):
        py = y + 45 + i * 30
        f.r(hx - 6, py - 6, 12, 12, '#d6b45c', '#7a6630', 2, 1)
        if bornes_esq:
            f.t(hx - 20, py + 5, n, 13, '#ffffff', 'end', 700)
        else:
            f.t(hx + 20, py + 5, n, 13, '#ffffff', 'start', 700)
        pinos[n] = (hx, py)
    b = borne(f, bx, y + 70, 4, 52, vertical=True, cor='#2a6fc0')
    for n, p in zip(['B+', 'B−', 'M+', 'M−'], b):
        if bornes_esq:
            f.t(p[0] + 26, p[1] + 6, n, 17, '#ffffff', 'start', 700)
        else:
            f.t(p[0] - 26, p[1] + 6, n, 17, '#ffffff', 'end', 700)
    pinos.update({'B+': b[0], 'B-': b[1], 'M+': b[2], 'M-': b[3]})
    return pinos


def tb6612(f, x, y, potencia_embaixo=False, titulo=True):
    w, h = 300, 150
    f.r(x, y, w, h, '#b0242a', '#5e1215', 10, 2)
    f.r(x + 118, y + 52, 64, 46, '#1d1e21', '#000', 3, 1)
    f.t(x + 150, y + 80, 'TB6612', 12, '#8e939a', 'middle', 700)
    pot = ['VM', 'VCC', 'GND', 'AO1', 'AO2', 'BO2', 'BO1', 'GND']
    sin = ['PWMA', 'AIN2', 'AIN1', 'STBY', 'BIN1', 'BIN2', 'PWMB', 'GND']
    yc, yb = y + 22, y + h - 22
    yp, ys = (yb, yc) if potencia_embaixo else (yc, yb)
    pinos = {}
    for i, (a, b) in enumerate(zip(pot, sin)):
        px = x + 28 + i * 35
        furo(f, px, yp, a, 'cima' if potencia_embaixo else 'baixo', 11)
        furo(f, px, ys, b, 'baixo' if potencia_embaixo else 'cima', 11)
        pinos.setdefault(a, (px, yp))
        pinos.setdefault(b, (px, ys))
    pinos['GND2'] = (x + 28 + 7 * 35, ys)
    if titulo:
        f.t(x + w / 2, y - 14, 'TB6612FNG (direção)', 20, '#1d1f23', 'middle', 700)
    return pinos


def porta_fusivel(f, x, y, valor, nota):
    """Porta-fusivel de painel visto de lado. Terminal do fundo a esquerda, tampa a direita."""
    f.r(x, y - 4, 38, 8, '#c9ccd1', '#6c7178', 2, 1)
    f.r(x + 36, y - 16, 64, 32, '#232427', '#000', 4, 1.5)
    f.r(x + 66, y + 14, 8, 30, '#c9ccd1', '#6c7178', 2, 1)
    f.r(x + 100, y - 26, 10, 52, '#3a3d42', '#000', 2, 1.5)
    f.r(x + 110, y - 22, 34, 44, '#1b1b1d', '#000', 6, 2)
    f.t(x + 127, y + 6, valor, 13, '#ffffff', 'middle', 700)
    f.t(x + 72, y - 36, nota, 14, '#1d1f23', 'middle', 700)
    f.t(x + 18, y - 12, 'fundo', 11, '#4a4e55', 'middle')
    f.t(x + 84, y + 40, 'lateral', 11, '#4a4e55', 'start')
    return {'fundo': (x + 2, y), 'lateral': (x + 70, y + 42)}


def botao(f, x, y):
    f.r(x, y, 70, 110, '#1b1b1d', '#000', 6, 2)
    f.r(x + 10, y + 10, 50, 90, '#2b2c30', '#000', 4, 1.5)
    f.t(x + 35, y + 42, 'I', 22, '#ffffff', 'middle', 700)
    f.t(x + 35, y + 86, 'O', 20, '#ffffff', 'middle', 700)
    pinos = {}
    for i, cor in enumerate(['#c9ccd1', '#c9ccd1', '#d9b45a']):
        px = x + 14 + i * 21
        f.r(px - 4, y + 110, 8, 24, cor, '#6c7178', 1, 1)
        pinos[str(i + 1)] = (px, y + 132)
    f.t(x + 82, y + 60, 'Botão', 18, '#1d1f23', 'start', 700)
    return pinos


def encoder(f, x, y, nome=True):
    cx, cy = x + 70, y + 70
    f.c(cx, cy, 70, '#2d2f33', '#000', 2)
    f.c(cx, cy, 20, '#9ba1a8', '#5f656c', 2)
    f.r(cx - 20, cy + 64, 40, 36, '#1b1b1d', '#000', 4, 1)
    if nome:
        f.t(cx + 84, cy + 6, 'Encoder Koyo', 18, '#1d1f23', 'start', 700)
    return {'marrom': (cx - 12, cy + 100), 'azul': (cx - 4, cy + 100),
            'preto': (cx + 4, cy + 100), 'branco': (cx + 12, cy + 100)}


def capacitor(f, x, y):
    """Eletrolitico com as pernas para cima."""
    f.r(x, y, 34, 56, '#24406b', '#0f203a', 6, 1.5)
    f.r(x + 24, y, 10, 56, '#c9ccd1')
    f.t(x + 6, y + 50, '+', 14, '#ffffff', 'start', 700)
    f.raw(f'<line x1="{x + 9}" y1="{y}" x2="{x + 9}" y2="{y - 14}" stroke="#9aa0a6" stroke-width="3"/>')
    f.raw(f'<line x1="{x + 27}" y1="{y}" x2="{x + 27}" y2="{y - 14}" stroke="#9aa0a6" stroke-width="3"/>')
    return {'+': (x + 9, y - 14), '-': (x + 27, y - 14)}


def resistor(f, x, y, valor, vertical=True, rotulo=True):
    faixas = {'10k': ['#7a4a24', '#111', '#f08a12', '#c9a227'],
              '1k': ['#7a4a24', '#111', '#d42b23', '#c9a227'],
              '330': ['#f08a12', '#f08a12', '#7a4a24', '#c9a227'],
              '18': ['#7a4a24', '#8c8f94', '#111', '#c9a227']}[valor]
    txt = (valor.replace('k', ' kΩ') if 'k' in valor else valor + ' Ω') if rotulo is True else rotulo
    if vertical:
        a, b = (x, y - 48), (x, y + 48)
        f.raw(f'<line x1="{x}" y1="{y - 48}" x2="{x}" y2="{y + 48}" stroke="#9aa0a6" stroke-width="3"/>')
        f.r(x - 10, y - 26, 20, 52, '#e6cf9c', '#a8905a', 8, 1.5)
        for i, c in enumerate(faixas):
            f.r(x - 10, y - 18 + i * 10 + (4 if i == 3 else 0), 20, 5, c)
        if txt:
            f.t(x + 16, y + 5, txt, 14, '#1d1f23', 'start', 700)
    else:
        a, b = (x - 48, y), (x + 48, y)
        f.raw(f'<line x1="{x - 48}" y1="{y}" x2="{x + 48}" y2="{y}" stroke="#9aa0a6" stroke-width="3"/>')
        f.r(x - 26, y - 10, 52, 20, '#e6cf9c', '#a8905a', 8, 1.5)
        for i, c in enumerate(faixas):
            f.r(x - 18 + i * 10 + (4 if i == 3 else 0), y - 10, 5, 20, c)
        if txt:
            f.t(x, y - 18, txt, 14, '#1d1f23', 'middle', 700)
    return a, b


def wago(f, x, y, n, nome):
    """Emenda tipo Wago, entradas viradas para a direita."""
    f.r(x, y, 46, n * 34 + 12, '#d9dcdf', '#8d9299', 6, 2)
    pts = []
    for i in range(n):
        py = y + 23 + i * 34
        f.r(x + 2, py - 12, 18, 24, '#f08a12', '#a35a07', 3, 1)
        f.c(x + 34, py, 7, '#555a60', '#2a2d31', 1)
        pts.append((x + 44, py))
    f.t(x + 23, y - 12, nome, 15, '#1d1f23', 'middle', 700)
    return pts


def barra_negativo(f, x0, x1, y):
    f.r(x0, y - 9, x1 - x0, 18, '#c9a54e', '#7d6526', 4, 2)
    f.t(x0, y + 40, 'barra de negativo (pode ser emendas tipo Wago ou uma régua de bornes)', 15, '#1d1f23',
        'start', 700, camada=f.topo)


def esp_sai(es, pino, lado, borda):
    x, y = es[pino]
    base = pino.split('@')[0]
    interno = pino.endswith('@Ld') or pino.endswith('@Rd') or (
        '@' not in pino and base in ('26', '18', '19', '23', '3V3', 'TCK', '22', '21', '17', '5V'))
    meio = 20 if interno else 0
    if lado == 'e':
        return [(x, y), (x - 10, y + meio), (borda, y + meio)] if interno else [(x, y), (borda, y)]
    return [(x, y), (x + 10, y + meio), (borda, y + meio)] if interno else [(x, y), (borda, y)]



def hw039(f, x, y, bornes_esq=False, titulo_cima=False):
    """Ponte H IBT-2 (BTS7960) vista de cima: placa azul, dissipador por baixo,
    borne verde de 4 posicoes e conector de 2 fileiras de 4 pinos."""
    w, h = 330, 300
    f.r(x + 8, y + h - 10, w - 16, 18, '#2a2c30', '#000', 3, 1.5)          # dissipador por baixo
    for i in range(14):
        f.r(x + 16 + i * 22, y + h + 2, 10, 8, '#3a3d42')
    f.r(x, y, w, h, '#1f6fb3', '#0f3d63', 12, 2)
    for cx, cy in ((x + 18, y + 18), (x + w - 18, y + 18), (x + 18, y + h - 18), (x + w - 18, y + h - 18)):
        f.c(cx, cy, 10, '#eceae5', '#d6dbe0', 4)
    sinal = 1 if not bornes_esq else -1
    for cx in (x + w / 2 - 55 * sinal, x + w / 2 + 25 * sinal):        # dois BTS7960, embaixo
        f.r(cx - 35, y + 212, 70, 50, '#2a2d31', '#111', 3, 1.5)
        for k in range(6):
            f.r(cx - 30 + k * 11, y + 262, 5, 12, '#c9ccd1')
        f.r(cx - 26, y + 202, 52, 10, '#c9ccd1', '#8d9299', 1, 1)
        f.t(cx, y + 242, 'BTS7960', 10, '#8e939a', 'middle', 700)
    nomes_bornes = ['B+', 'B−', 'M+', 'M−']
    if bornes_esq:
        bx, hx_fora, hx_dentro = x + 34, x + w - 44, x + w - 72
    else:
        bx, hx_fora, hx_dentro = x + w - 34, x + 44, x + 72
    capx = bx + (40 if bornes_esq else -40)
    f.c(capx, y + 36, 16, '#1b1b1d', '#000', 1.5)                          # capacitor
    f.c(capx, y + 36, 9, '#8d9299')
    b = borne(f, bx, y + 70, 4, 52, vertical=True, cor='#3fae6a')
    for n, p in zip(nomes_bornes, b):
        if bornes_esq:
            f.t(p[0] + 26, p[1] + 6, n, 17, '#ffffff', 'start', 700)
        else:
            f.t(p[0] - 26, p[1] + 6, n, 17, '#ffffff', 'end', 700)
    # conector 2 x 4: fileira de dentro R_..., fileira de fora L_...
    linhas = [('RPWM', 'LPWM'), ('R_EN', 'L_EN'), ('R_IS', 'L_IS'), ('VCC', 'GND')]
    x0, x1 = min(hx_fora, hx_dentro) - 14, max(hx_fora, hx_dentro) + 14
    f.r(x0, y + 96, x1 - x0, 4 * 28 + 4, '#1f1f22', '#000', 3, 1)
    pinos = {}
    for i, (r_, l_) in enumerate(linhas):
        py = y + 112 + i * 28
        for nome, px in ((r_, hx_dentro), (l_, hx_fora)):
            f.r(px - 6, py - 6, 12, 12, '#d6b45c', '#7a6630', 2, 1)
            pinos[nome] = (px, py)
        tx = x1 + 8 if not bornes_esq else x0 - 8
        txt = f'{l_} | {r_}' if not bornes_esq else f'{r_} | {l_}'
        f.t(tx, py + 4, txt, 12, '#ffffff', 'start' if not bornes_esq else 'end', 700)
    f.t(x + w / 2, y - 14 if titulo_cima else y + h + 34, 'Ponte H IBT-2 / HW-039 (BTS7960)', 20,
        '#1d1f23', 'middle', 700)
    pinos.update({'B+': b[0], 'B-': b[1], 'M+': b[2], 'M-': b[3]})
    return pinos


def wd2404(f, x, y, potencia_embaixo=True):
    """Driver WOTIOM WD-2404 (parecido com o TB6600): sinais isolados de um lado, potencia e motor do outro."""
    w, h = 340, 150
    f.r(x, y, w, h, '#1b1c20', '#000000', 8, 2)
    f.t(x + w / 2, y + h / 2 + 6, 'WD-2404', 17, '#8e939a', 'middle', 700)
    sin = ['ENA-', 'DIR-', 'PUL-', 'ENA+', 'DIR+', 'PUL+']
    pot = ['VCC', 'GND', 'A+', 'A-', 'B+', 'B-']
    yc, yb = y + 22, y + h - 22
    ys, yp = (yc, yb) if potencia_embaixo else (yb, yc)
    pinos = {}
    for nomes, yy, abaixo in ((sin, ys, not potencia_embaixo), (pot, yp, potencia_embaixo)):
        borne(f, x + 40, yy, 6, 50)
        for i, n in enumerate(nomes):
            px = x + 40 + i * 50
            f.t(px, yy + (-26 if abaixo else 38), n.replace('-', '\u2212'), 13, '#ffffff', 'middle', 700)
            pinos[n] = (px, yy)
    return pinos


def motor_passo(f, x, y, nome, w=130, h=90):
    f.r(x, y, w, h, '#9ba1a8', '#5f656c', 14, 2)
    for i in range(1, 5):
        f.raw(f'<line x1="{x + i * w / 5}" y1="{y + 4}" x2="{x + i * w / 5}" y2="{y + h - 4}" stroke="#868c93" stroke-width="2"/>')
    f.r(x + w, y + h / 2 - 12, 26, 24, '#c9ccd1', '#6c7178', 3, 1.5)
    f.t(x + w / 2, y + h + 28, nome, 17, '#1d1f23', 'middle', 700)
    pinos = {}
    for n, yy in (('B-', y + 20), ('B+', y + 38), ('A-', y + 56), ('A+', y + 74)):
        f.c(x + 6, yy, 4, '#c8a85a', '#6d5a2b', 1)
        f.t(x + 16, yy + 4, n.replace('-', '\u2212'), 12, '#1d1f23', 'start', 700)
        pinos[n] = (x + 6, yy)
    return pinos


def ina219(f, x, y, titulo='INA219 (bateria)', titulo_baixo=False):
    """Modulo INA219: borne VIN+ / VIN- em cima, 6 pinos embaixo."""
    w, h, passo = 150, 120, 20
    f.r(x, y, w, h, '#3b3f9e', '#1e2160', 8, 2)
    f.r(x + 92, y + 14, 44, 22, '#1b1b1d', '#000', 2, 1)
    f.t(x + 114, y + 30, 'R100', 10, '#c9ccd1', 'middle', 700)
    f.r(x + 96, y + 46, 26, 20, '#2a2d31', '#111', 2, 1)
    b = borne(f, x + 24, y + 24, 2, 40, cor='#3fae6a')
    f.t(b[0][0], y + 56, 'VIN+', 10, '#ffffff', 'middle', 700)
    f.t(b[1][0], y + 56, 'VIN−', 10, '#ffffff', 'middle', 700)
    pinos = {'VIN+': b[0], 'VIN-': b[1]}
    for i, n in enumerate(['VCC', 'GND', 'SCL', 'SDA', 'VIN−', 'VIN+']):
        px, py = x + 15 + i * passo, y + h - 12
        f.c(px, py, 6, '#d9b45a', '#8a6d2c', 1)
        f.c(px, py, 2.6, '#1a1a1a')
        f.t(px + 4, py - 10, n, 9, '#ffffff', 'start', 700, rot=-90)
        pinos.setdefault('p' + n, (px, py))
    f.t(x + w / 2, y + h + 24 if titulo_baixo else y - 12, titulo, 17, '#1d1f23', 'middle', 700)
    return pinos


# ------------------------------------------------------------------ folha 1, v2
def folha_energia():
    f = Folha(2600, 1840, 'Mini baja: montagem da alimentação',
              'Faça tudo com a bateria desconectada. Siga sempre os nomes impressos nas placas.')
    legenda(f, 1760, 40, [(VERMELHO, '+12 V'), (LARANJA, '+5 V'), (PRETO, 'negativo')])
    BAR = 1760
    barra_negativo(f, 330, 2560, BAR)

    bat = bateria(f, 40, 1240)
    f20 = fusivel_linha(f, 120, 1090, '20 A')
    f.etiqueta(40, 1040, 'fusível principal, junto da bateria', tam=14)
    wp = wago(f, 300, 560, 5, 'emenda +12 V')
    f.fio([bat['+'], (bat['+'][0], 1090), f20['a']], VERMELHO, 8)
    f.fio([f20['b'], (380, 1090), (380, wp[4][1]), wp[4]], VERMELHO, 8)
    f.fio([bat['-'], (bat['-'][0], 1170), (345, 1170), (345, BAR)], PRETO, 8)

    # tracao
    hw = hw039(f, 1500, 150, bornes_esq=True, titulo_cima=True)
    mt = motor(f, 1890, 440, 'Motor de tração', 170, 90)
    f.fio([wp[0], (460, wp[0][1]), (460, hw['B+'][1]), hw['B+']], VERMELHO, 9)
    f.etiqueta(560, 212, 'fio grosso (4 mm²) direto da emenda, sem passar pelo botão', VERMELHO, tam=14)
    f.fio([hw['B-'], (1440, hw['B-'][1]), (1440, BAR)], PRETO, 9)
    f.fio([hw['M-'], (1490, hw['M-'][1]), (1490, mt['a'][1]), mt['a']], CINZA, 8)
    f.fio([hw['M+'], (1470, hw['M+'][1]), (1470, mt['b'][1]), mt['b']], CINZA, 8)
    f.etiqueta(1845, 300, 'sinais: folha 2', tam=13)

    # ramal 2 A: porta-fusivel 1, botao, LM2596, ESP
    pf1 = porta_fusivel(f, 520, 690, '2 A', 'porta-fusível 1')
    bt = botao(f, 760, 600)
    lm = lm2596(f, 1000, 610, titulo_cima=True)
    f.fio([wp[1], (440, wp[1][1]), (440, pf1['fundo'][1]), pf1['fundo']], VERMELHO, 6)
    f.fio([pf1['lateral'], (pf1['lateral'][0], 770), (bt['1'][0], 770), bt['1']], VERMELHO, 6)
    ina = ina219(f, 820, 822, titulo_baixo=True)
    f.fio([bt['2'], (bt['2'][0], 800), (ina['VIN+'][0], 800), ina['VIN+']], VERMELHO, 6)
    f.fio([ina['VIN-'], (ina['VIN-'][0], 790), (980, 790), (980, lm['IN+'][1]), lm['IN+']], VERMELHO, 6)
    f.etiqueta(895, 997, 'pinos de baixo: folha 2', tam=12, ancora='middle')
    f.etiqueta(795, 582, 'teste os 3 pinos com o multímetro antes', '#8a1c14', tam=13, ancora='middle')
    f.fio([lm['IN-'], (lm['IN-'][0], 860), (1380, 860), (1380, BAR)], PRETO, 6)

    es = esp32(f, 1560, 560, 9, uso=('5V', 'GND@Rd'))
    f.t(1560 + 31 * 4.5, 545, 'ESP32 TTGO T7', 18, '#1d1f23', 'middle', 700)
    p5 = esp_sai(es, '5V', 'd', 1890)
    f.fio([lm['OUT+'], (1520, lm['OUT+'][1]), (1520, 940), (1890, 940)] + p5[::-1], LARANJA, 6)
    pg = esp_sai(es, 'GND@Rd', 'd', 1905)
    f.fio([lm['OUT-'], (1500, lm['OUT-'][1]), (1500, 955), (1905, 955)] + pg[::-1], PRETO, 6)
    f.etiqueta(1925, 803, 'OUT+ no 5V', '#b35c00', tam=13)
    f.etiqueta(1925, 778, 'OUT− no GND', tam=13)


    # ramal 3 A: driver WD-2404 e motor de passo da direcao
    pf2 = porta_fusivel(f, 520, 1000, '3 A', 'porta-fusível 2')
    tb = wd2404(f, 760, 1060, potencia_embaixo=True)
    cap = capacitor(f, 805, 1240)
    f.t(797, 1290, '470 µF', 13, '#1d1f23', 'end', 700)
    md = motor_passo(f, 1180, 1186, 'Motor de passo da direção')
    f.fio([wp[2], (420, wp[2][1]), (420, pf2['fundo'][1]), pf2['fundo']], VERMELHO, 6)
    f.fio([pf2['lateral'], (pf2['lateral'][0], 1250), (tb['VCC'][0], 1250), tb['VCC']], VERMELHO, 6)
    f.fio([cap['+'], (cap['+'][0], 1212), (tb['VCC'][0], 1212)], VERMELHO, 3, ponta=False)
    f.fio([cap['-'], (cap['-'][0], 1212), (tb['GND'][0], 1212)], PRETO, 3, ponta=False)
    f.emenda(tb['VCC'][0], 1212, VERMELHO)
    f.emenda(tb['GND'][0], 1212, PRETO)
    f.fio([tb['GND'], (tb['GND'][0], BAR)], PRETO, 5)
    for n, nivel in (('B-', 1206), ('B+', 1224), ('A-', 1242), ('A+', 1260)):
        f.fio([tb[n], (tb[n][0], nivel), md[n]], CINZA, 5)
    f.etiqueta(1112, 1100, 'VCC: de 9 a 42 V (12 V da bateria)', '#8a1c14', tam=13)

    # ramal 1 A: piscas, farois e buzzer
    f05 = fusivel_linha(f, 560, 1340, '1 A', '#4a4f57', 110)
    f.t(615, 1385, 'porta-fusível de linha 1 A (fora da case)', 14, '#1d1f23', 'middle', 700)
    f.fio([wp[3], (400, wp[3][1]), (400, 1340), f05['a']], VERMELHO, 6)
    de = d4184(f, 1500, 1170, 'Pisca esquerdo')
    dd = d4184(f, 1720, 1170, 'Pisca direito')
    df = d4184(f, 1990, 1170, 'Faróis', espelho=True)
    bz = buzzer(f, 2260, 1250)
    f.fio([f05['b'], (1470, 1340), (1470, 1135), (1660, 1135), (1660, de['VIN+'][1]), de['VIN+']], VERMELHO, 5)
    f.fio([(1660, 1135), (1880, 1135), (1880, dd['VIN+'][1]), dd['VIN+']], VERMELHO, 5)
    f.fio([(1880, 1135), (1975, 1135), (1975, df['VIN+'][1]), df['VIN+']], VERMELHO, 5)
    f.fio([(1975, 1135), (2190, 1135), (2190, bz['+'][1]), bz['+']], VERMELHO, 4)
    f.emenda(1975, 1135, VERMELHO)
    f.fio([df['VIN-'], (1950, df['VIN-'][1]), (1950, BAR)], PRETO, 5)
    fa, fb = farol_moto(f, 2250, 1600), farol_moto(f, 2410, 1600)
    f.fio([df['OUT+'], (2155, df['OUT+'][1]), (2155, 1515), (fb['+'][0], 1515), fb['+']], VERMELHO, 4)
    f.fio([(fa['+'][0], 1515), fa['+']], VERMELHO, 4)
    f.emenda(fa['+'][0], 1515, VERMELHO)
    f.fio([df['OUT-'], (2135, df['OUT-'][1]), (2135, 1700), (fb['-'][0], 1700), fb['-']], PRETO, 4)
    f.fio([(fa['-'][0], 1700), fa['-']], PRETO, 4)
    f.emenda(fa['-'][0], 1700, PRETO)
    f.etiqueta(2330, 1495, 'os dois faróis juntos, 0,1 A cada', tam=13, ancora='middle')
    f.emenda(1660, 1135, VERMELHO)
    f.emenda(1880, 1135, VERMELHO)
    f.fio([de['VIN-'], (1690, de['VIN-'][1]), (1690, BAR)], PRETO, 5)
    f.fio([dd['VIN-'], (1910, dd['VIN-'][1]), (1910, BAR)], PRETO, 5)
    f.fio([bz['-'], (bz['-'][0], 1400)], PRETO, 4)
    f.etiqueta(2205, 1430, 'preto do buzzer: no BC547 (folha 2)', tam=13)
    f.etiqueta(1675, 1110, 'OUT+ e OUT−: fita de LED de cada lado', tam=13, ancora='middle')

    # fitas WS2812 da frente: 5 V do LM2596
    fe = ws2812(f, 690, 440, 'Fita frente esquerda')
    fd = ws2812(f, 1010, 440, 'Fita frente direita')
    for a, b, cor in (('GND_d', 'GND_e', PRETO), ('DOUT', 'DIN', VERDE), ('5V_d', '5V_e', LARANJA)):
        f.fio([fe[a], fd[b]], cor, 4, ponta=False)
    f.fio([fd['5V_d'], (1300, fd['5V_d'][1]), (1300, lm['OUT+'][1])], LARANJA, 5)
    f.emenda(1300, lm['OUT+'][1], LARANJA)
    f.fio([fd['GND_d'], (1330, fd['GND_d'][1]), (1330, lm['OUT-'][1])], PRETO, 5)
    f.emenda(1330, lm['OUT-'][1], PRETO)
    f.fio([(600, fe['DIN'][1]), fe['DIN']], VERDE, 4)
    f.etiqueta(596, fe['DIN'][1] + 5, 'DIN: GPIO 5 (folha 2)', VERDE, tam=13, ancora='end')
    f.etiqueta(1010, 418, 'capacitor de 1000 µF entre 5V e GND, na entrada da fita', tam=13, ancora='middle')

    # luz de re: lampada de 2,7 V, ligada no 5 V com resistor de 18 ohm
    dr = d4184(f, 1110, 1420, 'Luz de ré')
    lr = luz_re(f, 900, 1560)
    f.fio([dr['VIN+'], (1240, dr['VIN+'][1]), (1240, 1390)], LARANJA, 5)
    f.etiqueta(1250, 1395, 'VIN+: +5 V do LM2596 (OUT+), nunca 12 V', '#b35c00', tam=13)
    f.fio([dr['VIN-'], (1270, dr['VIN-'][1]), (1270, BAR)], PRETO, 5)
    ra, rb = resistor(f, 1055, 1516, '18', rotulo=False)
    f.fio([dr['OUT+'], (1055, dr['OUT+'][1]), ra], LARANJA, 4)
    f.fio([rb, (1055, lr['+'][1]), lr['+']], LARANJA, 4)
    f.etiqueta(1040, 1521, '15 a 22 Ω, 5 W', tam=13, ancora='end')
    f.etiqueta(960, 1690, '2,7 V, 0,15 A', tam=13, ancora='middle')

    nota(f, 560, 300, 'O botão desliga a ESP, o INA219 e o que usa 5 V.\n'
         'O HW-039 e o driver WD-2404 continuam com 12 V.\n'
         'Para cortar tudo, desconecte a bateria.', 560, '#fdecea', '#d42b23', 17)
    return f


# ------------------------------------------------------------------ folha 2, v2
def folha_sinais():
    f = Folha(2300, 1560, 'Mini baja: fios de sinal da ESP32',
              'ESP vista de cima, com os pinos na posição real. Os negativos de tudo ficam unidos.')
    legenda(f, 1760, 34, [(LARANJA, '3V3 da ESP'), (PRETO, 'GND')])
    X0, Y0, S = 880, 430, 16
    uso = ('25', '27', '32', '4', 'GND@Rd', '22', '21', '17', '2', '5@Ld', '26', '18', '23', '3V3', 'TCK', '33', 'TMS')
    es = esp32(f, X0, Y0, S, uso)
    f.t(1040, 1150, 'ESP32 TTGO T7 V1.3', 22, '#1d1f23', 'middle', 700)
    BE, BD = X0 - 6, X0 + 31 * S + 6
    TY = 1430
    V33, GND = TY - 16, TY + 16

    f.r(120, TY - 40, 2150, 80, '#d8c39a', '#9c8a62', 6, 2)
    for i in range(89):
        f.c(140 + i * 24, TY - 16, 3, '#b39d70')
        f.c(140 + i * 24, TY + 16, 3, '#b39d70')
    f.raw(f'<line x1="130" y1="{V33}" x2="2260" y2="{V33}" stroke="#c8a24a" stroke-width="7"/>')
    f.raw(f'<line x1="130" y1="{GND}" x2="2260" y2="{GND}" stroke="#7b8088" stroke-width="7"/>')
    f.t(130, TY + 66, 'Placa perfurada: trilha 3V3 em cima e trilha GND embaixo. '
        'Também serve emenda com solda e termorretrátil.', 15, '#1d1f23', camada=f.topo)

    nomes = {'TMS': 'GPIO 14 (TMS)', 'TCK': 'GPIO 13 (TCK)', '3V3': '3V3', 'GND': 'GND'}

    def liga(pino, lado, resto, cor, w=5, tracejado=False, etq_cor=None):
        p = esp_sai(es, pino, lado, BE if lado == 'e' else BD)
        f.fio(p + resto, cor, w, tracejado=tracejado)
        base = pino.split('@')[0]
        etq = nomes.get(base, f'GPIO {base}')
        y = p[-1][1] + 5
        c = etq_cor or (cor if cor not in (BRANCO, AMARELO, LARANJA) else '#1d1f23')
        if lado == 'e':
            f.etiqueta(BE - 12, y, etq, c, tam=13, ancora='end')
        else:
            f.etiqueta(BD + 12, y, etq, c, tam=13)
        return p[-1][1]

    # ---- driver WD-2404, em cima: entradas isoladas, o - de cada uma no GND
    tb = wd2404(f, 900, 150, potencia_embaixo=False)
    f.t(1262, 172, 'Driver WD-2404', 22, '#1d1f23', 'start', 700)
    f.t(1262, 198, '(motor de passo da direção)', 17, '#1d1f23', 'start', 700)
    f.etiqueta(1262, 232, 'VCC, GND, A e B: folha 1', tam=13)
    y = esp_sai(es, '23', 'e', BE)[-1][1]
    liga('23', 'e', [(680, y), (680, 340), (tb['ENA+'][0], 340), tb['ENA+']], ROSA, etq_cor='#a8336e')
    y = esp_sai(es, '33', 'e', BE)[-1][1]
    liga('33', 'e', [(700, y), (700, 360), (tb['DIR+'][0], 360), tb['DIR+']], BRANCO)
    y = esp_sai(es, '32@Rf', 'd', BD)[-1][1]
    liga('32@Rf', 'd', [(1580, y), (1580, 320), (tb['PUL+'][0], 320), tb['PUL+']], ROXO)
    f.fio([tb['ENA-'], (tb['ENA-'][0], 300), (tb['PUL-'][0], 300), tb['PUL-']], PRETO, 4)
    f.fio([tb['DIR-'], (tb['DIR-'][0], 300)], PRETO, 4, ponta=False)
    f.emenda(tb['DIR-'][0], 300, PRETO)
    f.fio([(tb['ENA-'][0], 300), (880, 300), (880, 138), (2230, 138), (2230, GND)], PRETO, 4, ponta=False)
    f.emenda(880, 138, PRETO)
    f.emenda(2230, GND, PRETO)
    f.etiqueta(1262, 268, 'ENA+ é opcional: sem ele o motor fica sempre travado', tam=12)

    # ---- ponte H IBT-2, a direita
    hw = hw039(f, 1840, 360)
    y = esp_sai(es, '26', 'e', BE)[-1][1]
    liga('26', 'e', [(740, y), (740, 400), (1700, 400), (1700, hw['LPWM'][1]), hw['LPWM']], AZUL)
    rp, re_, le, gn, vc = hw['RPWM'], hw['R_EN'], hw['L_EN'], hw['GND'], hw['VCC']
    y = esp_sai(es, '25@Rf', 'd', BD)[-1][1]
    liga('25@Rf', 'd', [(1560, y), (1560, rp[1] - 14), (rp[0] - 14, rp[1] - 14), rp], AMARELO)
    y = esp_sai(es, '27@Rf', 'd', BD)[-1][1]
    liga('27@Rf', 'd', [(1540, y), (1540, re_[1] - 14), (re_[0] - 14, re_[1] - 14), re_], VERDE)
    f.fio([re_, le], VERDE, 4, ponta=False)
    ra, rb = resistor(f, 1820, le[1] + 48, '10k', rotulo=False)
    f.fio([le, ra], VERDE, 3, ponta=False)
    f.fio([gn, (gn[0], 620), (2230, 620)], PRETO, 4)
    f.fio([rb, (1820, 620), (gn[0], 620)], PRETO, 3, ponta=False)
    f.emenda(gn[0], 620, PRETO)
    f.fio([vc, (vc[0], 640), (2250, 640)], LARANJA, 4)
    f.emenda(2230, 620, PRETO)
    f.emenda(2250, 640, LARANJA)
    f.etiqueta(2005, 742, 'R_EN e L_EN juntos, com 10 kΩ de L_EN para GND', tam=13, ancora='middle')
    f.etiqueta(2005, 769, 'R_IS e L_IS: sem ligação', tam=13, ancora='middle')
    f.etiqueta(2005, 796, 'B+, B−, M+ e M−: folha 1', tam=13, ancora='middle')

    # ---- pisca esquerdo e sensor, em cima a esquerda
    de = d4184(f, 60, 170, 'D4184 pisca esq.', cima=True)
    vl = vl53(f, 250, 160)
    y = esp_sai(es, '18', 'e', BE)[-1][1]
    liga('18', 'e', [(590, y), (590, 480), (de['TRIG'][0], 480), de['TRIG']], ROSA, etq_cor='#a8336e')
    f.fio([de['GND'], (de['GND'][0], GND)], PRETO, 4)
    f.emenda(de['GND'][0], GND, PRETO)
    y = esp_sai(es, 'TMS', 'e', BE)[-1][1]
    liga('TMS', 'e', [(550, y), (550, 450), (vl['SCL'][0], 450), vl['SCL']], AMARELO)
    y = esp_sai(es, 'TCK', 'e', BE)[-1][1]
    liga('TCK', 'e', [(570, y), (570, 430), (vl['SDA'][0], 430), vl['SDA']], AZUL)
    y = esp_sai(es, '4@Rf', 'd', BD)[-1][1]
    liga('4@Rf', 'd', [(1414, y), (1414, 1090), (510, 1090), (510, 470), (vl['XSHUT'][0], 470), vl['XSHUT']], VERDE)
    f.fio([vl['VIN'], (vl['VIN'][0], V33)], LARANJA, 4)
    f.fio([vl['GND'], (vl['GND'][0], GND)], PRETO, 4)
    f.emenda(vl['VIN'][0], V33, LARANJA)
    f.emenda(vl['GND'][0], GND, PRETO)

    # ---- INA219: mesmo I2C do sensor; 3V3 e GND em barramentos proprios
    ina = ina219(f, 495, 284)
    sc, sd, vc, gn = ina['pSCL'], ina['pSDA'], ina['pVCC'], ina['pGND']
    f.fio([sc, (sc[0], 450)], AMARELO, 4)
    f.fio([sd, (sd[0], 430)], AZUL, 4)
    f.emenda(sc[0], 450, AMARELO)
    f.emenda(sd[0], 430, AZUL)
    f.fio([vc, (vc[0], 410), (482, 410), (482, 122), (2250, 122), (2250, V33)], LARANJA, 4)
    f.fio([gn, (gn[0], 420), (470, 420), (470, 152), (880, 152)], PRETO, 4)
    f.emenda(2250, V33, LARANJA)
    f.emenda(880, 152, PRETO)
    f.etiqueta(652, 318, 'VIN+ e VIN−: folha 1', tam=12)

    # ---- alimentacao da ESP para as trilhas
    y = esp_sai(es, '3V3', 'e', BE)[-1][1]
    liga('3V3', 'e', [(655, y), (655, V33)], LARANJA, etq_cor='#b35c00')
    f.emenda(655, V33, LARANJA)
    y = esp_sai(es, 'GND@Rd', 'd', BD)[-1][1]
    liga('GND@Rd', 'd', [(1399, y), (1399, GND)], PRETO)
    f.emenda(1399, GND, PRETO)

    # ---- buzzer com BC547 e pisca direito, embaixo a direita
    y = esp_sai(es, '22', 'd', BD)[-1][1]
    liga('22', 'd', [(1460, y), (1460, 1320), (1482, 1320)], AMARELO)
    ra, rb = resistor(f, 1530, 1320, '1k', vertical=False)
    q = bc547(f, 1640, 1150)
    bz = buzzer(f, 1540, 1078)
    f.fio([rb, (q['B'][0], 1320), q['B']], AMARELO, 4, ponta=False)
    r2a, r2b = resistor(f, 1600, 1372, '10k', rotulo=False)
    f.fio([(1600, 1320), r2a], AMARELO, 3, ponta=False)
    f.emenda(1600, 1320, AMARELO)
    f.fio([r2b, (1600, GND)], PRETO, 3, ponta=False)
    f.etiqueta(1572, 1380, '10 kΩ', tam=12, ancora='end')
    f.fio([q['E'], (q['E'][0], GND)], PRETO, 4)
    f.fio([q['C'], (q['C'][0], 1282), (bz['-'][0], 1282), bz['-']], PRETO, 4)
    f.emenda(1600, GND, PRETO)
    f.emenda(q['E'][0], GND, PRETO)
    f.fio([bz['+'], (bz['+'][0], 1130), (1500, 1130)], VERMELHO, 4, ponta=False)
    f.etiqueta(1495, 1135, '+12 V (folha 1)', VERMELHO, tam=12, ancora='end')

    dd = d4184(f, 2000, 1000, 'D4184 pisca dir.', cima=True)
    y = esp_sai(es, '21', 'd', BD)[-1][1]
    liga('21', 'd', [(1444, y), (1444, 980), (1960, 980), (1960, 1300), (dd['TRIG'][0], 1300), dd['TRIG']], AZUL)
    f.fio([dd['GND'], (dd['GND'][0], GND)], PRETO, 4)
    f.emenda(dd['GND'][0], GND, PRETO)

    # ---- farois, GPIO 17
    df = d4184(f, 1780, 1080, 'D4184 faróis', cima=True)
    y = esp_sai(es, '17', 'd', BD)[-1][1]
    liga('17', 'd', [(1429, y), (1429, 1008), (1740, 1008), (1740, 1340), (df['TRIG'][0], 1340), df['TRIG']], MARROM)
    f.fio([df['GND'], (df['GND'][0], GND)], PRETO, 4)
    f.emenda(df['GND'][0], GND, PRETO)

    # ---- fitas WS2812, GPIO 5 com 330 ohm
    y = esp_sai(es, '5@Ld', 'e', BE)[-1][1]
    ra, rb = resistor(f, 700, y, '330', vertical=False, rotulo=False)
    liga('5@Ld', 'e', [rb], VERDE)
    f.fio([ra, (610, y)], VERDE, 4)
    f.etiqueta(604, y + 28, '330 Ω, DIN da fita (folha 1)', VERDE, tam=12)

    # ---- luz de re, GPIO 2, embaixo da ESP
    dr = d4184(f, 1236, 1120, '')
    f.t(1222, 1318, 'D4184 luz de ré', 18, '#1d1f23', 'end', 700)
    y = esp_sai(es, '2', 'd', BD)[-1][1]
    liga('2', 'd', [(1388, y), (1388, 1382), (dr['TRIG'][0], 1382), dr['TRIG']], ROXO)
    f.fio([dr['GND'], (dr['GND'][0], GND)], PRETO, 4)
    f.emenda(dr['GND'][0], GND, PRETO)

    nota(f, 870, 1180, 'Nunca ligue 12 V em um pino da ESP.\n'
         'Para usar o USB, solte antes o fio\nde 5 V do LM2596.', 340, '#fdecea', '#d42b23', 14)
    return f


def renderiza(svgs):
    import glob
    import subprocess
    exe = glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))
    if exe:
        for caminho_svg in svgs:
            c = open(caminho_svg).read()
            w = int(c.split('width="')[1].split('"')[0])
            h = int(c.split('height="')[1].split('"')[0])
            subprocess.run([exe[-1], '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1.5',
                            f'--window-size={w},{h}', f'--screenshot={caminho_svg[:-4]}.png', 'file://' + caminho_svg],
                           check=True, capture_output=True)
        return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROME') or None)
        for caminho_svg in svgs:
            pg = b.new_page(device_scale_factor=1.5)
            conteudo = open(caminho_svg).read()
            w = int(conteudo.split('width="')[1].split('"')[0])
            h = int(conteudo.split('height="')[1].split('"')[0])
            pg.set_viewport_size({'width': w, 'height': h})
            pg.set_content(f'<html><body style="margin:0">{conteudo}</body></html>')
            pg.screenshot(path=caminho_svg[:-4] + '.png', full_page=False)
        b.close()


if __name__ == '__main__':
    a = folha_energia().salvar('montagem_1_alimentacao')
    b = folha_sinais().salvar('montagem_2_sinais')
    renderiza([a, b])
    print('ok')
