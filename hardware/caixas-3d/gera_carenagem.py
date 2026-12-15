"""Carenagem da frente do mini baja, com o sensor de distancia embutido (STL, em mm).

Uso: python3 gera_carenagem.py   (precisa de manifold3d, numpy e Pillow; usa gera_fita.py)

Medidas do usuario (vista de lado, a partir do tubo vertical da frente):
  A = 63,3 mm  do tubo vertical ate a frente da curva (lado de fora do tubo)
  B = 35 mm    altura do ponto mais para a frente, a partir de baixo
  C = 6,5 mm   tubo curvo
  D = 48 mm    as laterais vao da ponta da frente 48 mm para dentro
  150 mm entre os dois tubos curvos (por fora de cada tubo) e 115 mm de altura
  ate a haste horizontal.
A curva de lado vem do risco que o usuario fez em folha A4, moldando um arame nos dois
tubos (media dos dois riscos, perspectiva corrigida pelos cantos da folha).

Eixos: x de um lado ao outro (0 no meio), y para cima (0 no tubo de baixo),
z para a frente (0 no tubo vertical).

A casca sai em duas metades, divididas no meio, que imprimem deitadas na lateral, sem
suporte, e se colam sobre uma lingueta. Ela encosta por fora nos tubos curvos e e presa
por abracadeiras nas hastes de cima e de baixo. A placa do sensor fica num trilho atras
de uma janela aberta e fica presa entre as duas metades.
"""
import math
import os

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

import gera_fita as gf

SAIDA = os.path.dirname(os.path.abspath(__file__))

# ---------------- medidas do chassi ----------------
ENTRE_TUBOS = 150.0 - 6.5    # 150 por fora dos tubos curvos = 143,5 de centro a centro
A, B, D, ALTURA = 63.3, 35.0, 48.0, 115.0
R_TUBO = 6.5 / 2
XT = ENTRE_TUBOS / 2
ZT = A - R_TUBO              # ponta da curva, no centro do tubo
Z_TRAS = A - D               # borda de tras da carenagem

# ---------------- casca ----------------
FOLGA, ESP = 1.5, 2.0         # folga entre o tubo e a frente da casca
R_IN = R_TUBO + FOLGA
R_OUT = R_IN + ESP
X_LADO = XT + R_IN           # face de dentro da lateral

# ---------------- rasgos para abracadeira nas hastes horizontais ----------------
X_RASGOS = (18.0, 52.0)      # distancia do meio, em cada metade
RASGO = (8.0, 2.8, 7.0)      # largura, abertura, distancia da borda (a de cima em cima, a de tras embaixo)

# ---------------- sensor (placa de 18 x 15 mm) ----------------
PLACA = (18.0, 15.0, 1.6)
Y_S = 97.0                   # centro do sensor, logo abaixo da haste
SOBE = 3.0                   # sensor olha um pouco para cima
JAN = (14.0, 10.0)           # janela: largura e altura na face da placa
ABRE = math.tan(math.radians(15))   # a janela abre 15 graus para cima e para baixo
BOSS_X = 12.5
SOLDA, SOLDA_ALT = 2.5, 4.0  # folga para a solda: quanto vai para a frente e quanto sobe


# ---------------- perfil de lado ----------------
# lado de fora do tubo curvo, pontos (z, y), tirados do risco na folha
RISCO = [
    (16.9, -3.3), (19.9, -3.3), (22.9, -3.1), (25.9, -2.6), (28.8, -1.8),
    (31.6, -0.7), (34.4, 0.3), (37.1, 1.5), (39.9, 2.8), (42.5, 4.2),
    (45.1, 5.7), (47.6, 7.4), (49.9, 9.3), (52.2, 11.3), (54.3, 13.4),
    (56.3, 15.6), (58.0, 18.1), (59.6, 20.6), (60.9, 23.3), (61.9, 26.1),
    (62.7, 29.0), (63.1, 32.0), (63.3, 35.0), (63.2, 38.0), (62.7, 41.0),
    (62.0, 43.9), (61.1, 46.7), (59.9, 49.5), (58.6, 52.2), (57.2, 54.8),
    (55.6, 57.4), (53.9, 59.9), (52.2, 62.3), (50.3, 64.7), (48.5, 67.0),
    (46.5, 69.3), (44.5, 71.5), (42.4, 73.7), (40.4, 75.9), (38.3, 78.0),
    (36.2, 80.2), (34.1, 82.4), (32.1, 84.5), (30.0, 86.7), (27.8, 88.8),
    (25.7, 90.9), (23.6, 93.0), (21.4, 95.1), (19.2, 97.1), (17.0, 99.1),
    (14.8, 101.2), (12.5, 103.2), (10.3, 105.2), (8.0, 107.1), (6.9, 108.1),
]


def linha_centro():
    """Centro do tubo: o risco recuado do raio do tubo, com o trecho reto de baixo
    e a reta de cima prolongada ate passar da haste."""
    p = np.array(RISCO)
    d = p[-1] - p[-6]
    p = np.vstack([p, p[-1] + d / d[1] * (ALTURA + 8.0 - p[-1, 1])])
    t = np.gradient(p, axis=0)
    t = t / np.linalg.norm(t, axis=1)[:, None]
    c = p + R_TUBO * np.c_[-t[:, 1], t[:, 0]]       # para dentro da curva
    return [(-30.0, 0.0)] + [(float(z), float(y)) for z, y in c]


def secao_zy(pts_zy):
    """Secao 2D a partir de pontos (z, y); por dentro usa (u, v) = (-z, y)."""
    return gf.secao([(-z, y) for z, y in pts_zy])


def ret_zy(z0, z1, y0, y1):
    return secao_zy([(z0, y0), (z1, y0), (z1, y1), (z0, y1)])


def prisma_x(cs, x0, x1):
    # girando 90 graus em y, o ponto (u, v, h) vai para (h, v, -u) = (h, y, z)
    return cs.extrude(x1 - x0).rotate((0, 90, 0)).translate((x0, 0, 0))


CENTRO = linha_centro()
_pc = np.array(CENTRO)
Z_HASTE = float(np.interp(ALTURA, _pc[3:, 1], _pc[3:, 0]))       # onde fica a haste de cima
REGIAO = secao_zy(CENTRO + [(-45.0, CENTRO[-1][1])])
CORTE = ret_zy(Z_TRAS, 300, -50, ALTURA)               # laterais: ate a borda de tras
CORTE_F = CORTE + ret_zy(-20, 300, 70, ALTURA)         # frente: sobe ate a haste


def perfil(off):
    return REGIAO.offset(off, JoinType.Round, 2.0, 96)


def z_frente(y):
    """Face de fora da casca na altura y."""
    b = (perfil(R_OUT) ^ ret_zy(-100, 300, y - 0.05, y + 0.05)).bounds()
    return -b[0]


# ---------------- sensor ----------------
Z_F = z_frente(Y_S + PLACA[1] / 2) - 1.4      # frente da placa: 1,4 mm de aba em cima


def gira_sensor(cs):
    """Inclina para cima em volta do centro do sensor."""
    return cs.translate((Z_F, -Y_S)).rotate(-SOBE).translate((-Z_F, Y_S))


def boss_zy():
    r = ret_zy(Z_F - 1.9 - 2.5, 300, Y_S - PLACA[1] / 2 - 3.0, Y_S + PLACA[1] / 2 + 1.5)
    return r ^ perfil(R_OUT)


def cortes_sensor():
    meia_y = PLACA[1] / 2 + 0.15
    # a placa fica presa entre as duas metades: o trilho e fechado em cima
    trilho = gira_sensor(ret_zy(Z_F - 1.9, Z_F, Y_S - meia_y, Y_S + meia_y))
    atras = gira_sensor(ret_zy(-60, Z_F - 1.9 + 0.01, Y_S - meia_y - 4.0, Y_S + PLACA[1] / 2 + 1.5))
    w, h = JAN
    jan = gira_sensor(secao_zy([(Z_F - 0.01, Y_S - h / 2), (Z_F - 0.01, Y_S + h / 2),
                                (Z_F + 40, Y_S + h / 2 + 40 * ABRE), (Z_F + 40, Y_S - h / 2 - 40 * ABRE)]))
    # solda dos pinos, na face da frente da placa, junto da borda de baixo
    solda = gira_sensor(ret_zy(Z_F - 0.01, Z_F + SOLDA, Y_S - meia_y, Y_S - meia_y + SOLDA_ALT))
    return [prisma_x(solda, -(PLACA[0] / 2 + 0.3), PLACA[0] / 2 + 0.3),
            prisma_x(trilho, -(PLACA[0] / 2 + 0.3), PLACA[0] / 2 + 0.3),
            prisma_x(atras, -8.0, 8.0),
            prisma_x(jan, -w / 2, w / 2)]


def placa_sensor():
    pcb = prisma_x(gira_sensor(ret_zy(Z_F - 1.75, Z_F - 0.15, Y_S - 7.5, Y_S + 7.5)), -9.0, 9.0)
    plugue = prisma_x(gira_sensor(ret_zy(Z_F - 1.9 - 25, Z_F - 1.9, Y_S - 8.5, Y_S - 0.5)), -7.8, 7.8)
    chip = prisma_x(gira_sensor(ret_zy(Z_F - 0.15, Z_F + 0.75, Y_S - 1.2, Y_S + 1.2)), -2.2, 2.2)
    return pcb, chip, plugue


# ---------------- metades ----------------
def metade_direita(com_lingueta=True):
    casca = (perfil(R_OUT) - perfil(R_IN)) ^ CORTE_F
    m = prisma_x(casca, 0, X_LADO + ESP)
    m = m + prisma_x(perfil(R_OUT) ^ CORTE, X_LADO, X_LADO + ESP)
    boss = boss_zy()
    m = m + prisma_x(boss, 0, BOSS_X)
    if com_lingueta:
        # lingueta de colar: passa 8 mm para o lado da outra metade, por dentro da casca dela
        livre = boss.offset(0.4, JoinType.Miter)
        m = m + prisma_x(((perfil(R_IN - 0.15) - perfil(R_IN - 1.35)) ^ CORTE_F) - livre, -8.0, 0.01)
        m = m + prisma_x(((perfil(R_IN + 0.01) - perfil(R_IN - 1.35)) ^ CORTE_F) - livre, 0.0, 6.0)
    m = m - tubos(R_TUBO + 0.05, so_curvos=True) - rasgos_hastes()
    for c in cortes_sensor():
        m = m - c
    # nada passa da borda de tras nem acima da haste
    m = m ^ gf.caixa(-20, X_LADO + ESP, -50, ALTURA, -20, 200)
    # descarta lascas de volume zero que sobram das operacoes
    return max(m.decompose(), key=lambda p: p.volume())


def rasgos_hastes():
    """Rasgos da metade direita. Em cima, na frente, logo abaixo da haste; embaixo,
    iguais, perto da borda de tras."""
    m = None
    for x in X_RASGOS:
        w, h, d = RASGO
        c = gf.caixa(x - w / 2, x + w / 2, ALTURA - d - h / 2, ALTURA - d + h / 2, 0, 120)
        c = c + gf.caixa(x - w / 2, x + w / 2, -30, -1.0, Z_TRAS + d - h / 2, Z_TRAS + d + h / 2)
        m = c if m is None else m + c
    return m


def tubos(r=R_TUBO, so_curvos=False):
    """Tubos do chassi para a previa e para conferir: os dois curvos e a haste."""
    pts = CENTRO
    t = None
    for xt in (XT, -XT):
        for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
            L = math.hypot(z1 - z0, y1 - y0)
            th = math.degrees(math.atan2(-(y1 - y0), z1 - z0))
            c = Manifold.cylinder(L, r, r, 32).rotate((th, 0, 0)).translate((xt, y0, z0))
            c = c + Manifold.sphere(r, 32).translate((xt, y1, z1))
            t = c if t is None else t + c
    if so_curvos:
        return t
    haste = Manifold.cylinder(2 * XT, r, r, 24).rotate((0, 90, 0)).translate((-XT, ALTURA, Z_HASTE))
    return t + haste


def para_mesa(m, lado):
    """Deita a metade sobre a lateral."""
    g = m.rotate((0, 90 if lado > 0 else -90, 0))
    return g.translate((0, 0, -g.bounding_box()[2]))


def gabarito():
    """Chapa de 2 mm com a curva de fora do tubo, para conferir no carro antes de imprimir."""
    faixa = (perfil(R_TUBO + 8.0) - perfil(R_TUBO)) ^ CORTE_F
    g = faixa.extrude(2.0)
    bb = g.bounding_box()
    return g.translate((-bb[0], -bb[1], 0))


def previa(dir_, esq):
    from PIL import Image, ImageDraw, ImageFont
    AZUL, AZUL2, PCB, PRETO, CHIP, TUBO = ((0.10, 0.36, 0.86), (0.16, 0.44, 0.92), (0.12, 0.12, 0.16),
                                          (0.08, 0.08, 0.09), (0.45, 0.42, 0.3), (0.2, 0.2, 0.22))
    BRANCO = (0.93, 0.92, 0.88)
    pcb, chip, plugue = placa_sensor()
    tb = tubos()
    try:
        fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
        fonte_p = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except OSError:
        fonte = fonte_p = ImageFont.load_default()
    W, H = 1000, 640
    tudo = [(tb, TUBO, 0), (dir_, AZUL, 0), (esq, AZUL2, 0), (pcb, PCB, 0), (chip, CHIP, 0.1), (plugue, PRETO, 0)]
    vistas = []
    im, _ = gf.renderiza(tudo, -35, -18, (W, H)); vistas.append((im, 'Montada no chassi'))
    im, _ = gf.renderiza(tudo, 0, 0, (W, H)); vistas.append((im, 'De frente: janela do sensor logo abaixo da haste'))
    im, _ = gf.renderiza(tudo, -90, 0, (W, H)); vistas.append((im, 'De lado: curva tirada do seu risco'))
    im, _ = gf.renderiza([(tb, TUBO, 0), (dir_, AZUL, 0)], 180 + 35, -20, (W, H))
    vistas.append((im, 'Por dentro: encosta nos tubos, sem apoios'))
    im, _ = gf.renderiza([(dir_.translate((45, 0, 0)), AZUL, 0), (esq.translate((-45, 0, 0)), AZUL2, 0),
                          (pcb, PCB, 0), (plugue, PRETO, 0)],
                         -30, -20, (W, H))
    vistas.append((im, 'As duas metades e a placa, que fica presa entre elas'))
    im, _ = gf.renderiza([(para_mesa(dir_, 1).translate((0, 0, 0)), AZUL, 0),
                          (para_mesa(esq, -1).translate((0, -130, 0)), AZUL2, 0)], -25, -45, (W, H))
    vistas.append((im, 'Na mesa: cada metade deitada na lateral, sem suporte'))
    folha = Image.new('RGB', (3 * W, 2 * H + 120), (236, 234, 229))
    dr = ImageDraw.Draw(folha)
    dr.text((40, 30), 'Mini baja: carenagem da frente com o sensor embutido', fill=(29, 31, 35), font=fonte)
    dr.text((40, 72), 'Duas metades que se encontram no meio, presas por abraçadeiras nas hastes de cima e de baixo. '
            'Medidas: A 63,3, B 35, D 48, 150 por fora dos tubos, 115 de altura.', fill=(60, 62, 66), font=fonte_p)
    for i, (im, txt) in enumerate(vistas):
        x, y = (i % 3) * W, 120 + (i // 3) * H
        folha.paste(im, (x, y))
        dr.text((x + 40, y + H - 44), txt, fill=(29, 31, 35), font=fonte_p)
    folha.save(os.path.join(SAIDA, 'previa_carenagem.png'))


if __name__ == '__main__':
    dir_ = metade_direita(True)
    esq = metade_direita(False).mirror((1, 0, 0))
    for nome, m, lado in (('direita', dir_, 1), ('esquerda', esq, -1)):
        s = para_mesa(m, lado)
        assert s.status().name == 'NoError', nome
        gf.salva_stl(s, f'carenagem_{nome}.stl')
        bb = s.bounding_box()
        print(f'carenagem_{nome}.stl: {bb[3] - bb[0]:.1f} x {bb[4] - bb[1]:.1f} x {bb[5] - bb[2]:.1f} mm, '
              f'{s.volume() / 1000:.1f} cm3, pecas {len(m.decompose())}')
    gf.salva_stl(gabarito(), 'carenagem_gabarito_curva.stl')
    pcb, chip, plugue = placa_sensor()
    tb = tubos()
    for k, p in (('placa', pcb), ('chip', chip), ('plugue', plugue), ('tubos', tb)):
        print(k, 'x dir', round((p ^ dir_).volume(), 3), 'x esq', round((p ^ esq).volume(), 3))
    print('dir x esq', round((dir_ ^ esq).volume(), 3))
    print('Z_F', round(Z_F, 2), 'Z_TRAS', Z_TRAS, 'haste de cima em z', round(Z_HASTE, 1))
    previa(dir_, esq)
    print('ok')
