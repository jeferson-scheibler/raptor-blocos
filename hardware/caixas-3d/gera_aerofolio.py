"""Aerofolio DRS do mini baja: pe com presilha e acionamento da aba por servo (STL, em mm).

Uso: python3 gera_aerofolio.py   (precisa de manifold3d, numpy e Pillow; usa gera_fita.py)

Parte do projeto do usuario (STEP convertido em `aerofolio_original/`): asa de baixo,
aba de cima com pinos de 4 mm, placa lateral com furo de 4,1 mm e o pe.

Tudo aqui esta no sistema da placa lateral: x para a frente do carro, y para cima,
z ao longo da envergadura (face de dentro da placa em z = 0, a asa fica em z < 0).

Mecanismo estilo aeromodelo, escondido atras da placa:
  - a aba ganha um bracinho para baixo, perto da placa do lado do servo;
  - o servo MG90S fica embaixo da asa, preso num suporte parafusado na face de dentro
    da placa, com o eixo bem embaixo do eixo da aba;
  - uma varinha de arame de 1 mm (dobra em Z nas pontas) liga o bracinho da aba ao braco
    do servo. Os dois bracos tem 10 mm: paralelogramo, a aba gira o mesmo angulo do servo.
DRS aberto = aba gira 30 graus e fica mais deitada.
"""
import math
import os
import struct

import numpy as np
from manifold3d import CrossSection, Manifold, Mesh

import gera_fita as gf
from gera_fita import caixa

AQUI = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(AQUI, 'aerofolio_original')

# ---------------- montagem do projeto do usuario ----------------
PIVO = (-285.65, 40.58)          # furo da placa lateral = eixo da aba
DESLOCA_ABA = (-7.5, 0.0, 0.0)   # no STEP o pino da aba estava 7,5 mm a frente do furo da placa
ASA_FENDA = (-274.0, -221.9, 27.0, 30.1)   # encaixe da asa na placa (x0, x1, y0, y1)
ABRE = 30.0                      # DRS aberto

# ---------------- bracos e varinha ----------------
BRACO = 10.0                     # distancia do eixo ate o furo, na aba e no servo
ANG_MEIO = 210.0                 # bracos para tras e para baixo: a varinha passa longe do eixo do servo
R_ARAME = 0.65                   # furo para arame de 1 mm
Z_BRACO_ABA = (-3.5, -1.0)       # espessura do bracinho da aba
Z_VARINHA = -4.5                 # a varinha corre por baixo dos dois bracos

# ---------------- servo MG90S ----------------
SERVO_Y = 18.0                   # eixo do servo, bem embaixo do eixo da aba
O_SERVO = (PIVO[0], SERVO_Y)
Z_TOPO_SERVO = -8.2              # face de cima do servo (lado do eixo, virado para a placa)
CORPO = (22.8, 12.2, 22.7)       # comprimento, largura, altura ate a face de cima
EIXO_DA_PONTA = 5.9              # eixo a 5,9 mm de uma ponta do corpo
ABAS_COMPR, ABA_ESP, ABA_ABAIXO = 32.5, 2.5, 4.3   # abas de fixacao do servo
FURO_ABAS = 27.8

# ---------------- suporte do servo ----------------
Z_SUP = (-12.5, -9.0)            # placa do suporte, onde as abas do servo encostam
FLANGE_X = (-268.0, -261.0)      # pe do suporte, parafusado na placa lateral
FLANGE_Y = (15.0, 25.0)
PARAF_FLANGE = [(-264.5, 17.5), (-264.5, 22.5)]   # M2 x 10

# ---------------- pe ----------------
R_TUBO = 6.5 / 2
R_CANAL = R_TUBO + 0.1
BOCA = 6.0                       # boca do C: o tubo de 6,5 entra com pressao
PE_X = -57.5                     # meio do pe
PE_Z_TUBO = -25.0                # centro do tubo (embaixo do pe)
PE_Y = (47.25, 84.01)            # comprimento da base do pe


def le_stl(nome):
    b = open(os.path.join(ORIG, nome), 'rb').read()
    n = struct.unpack('<I', b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))
    v = a['v'].reshape(-1, 3).astype(np.float64)
    q = np.round(v * 1e4).astype(np.int64)
    _, idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    return Manifold(Mesh(vert_properties=v[idx].astype(np.float32), tri_verts=inv.reshape(-1, 3).astype(np.uint32)))


def ponto(centro, r, ang):
    a = math.radians(ang)
    return (centro[0] + r * math.cos(a), centro[1] + r * math.sin(a))


def gira_em(m, centro, ang):
    return m.translate((-centro[0], -centro[1], 0)).rotate((0, 0, ang)).translate((centro[0], centro[1], 0))


def placa_xy(pts_ou_cs, z0, z1):
    cs = pts_ou_cs if isinstance(pts_ou_cs, CrossSection) else gf.secao(pts_ou_cs)
    return cs.extrude(z1 - z0).translate((0, 0, z0))


def circulo(c, r):
    return CrossSection.circle(r, 48).translate(c)


# ---------------- pecas ----------------
ANG_FECHADO = ANG_MEIO - ABRE / 2


def faz_aba():
    """Aba do usuario no lugar certo, com o bracinho do lado do servo (DRS fechado)."""
    aba = le_stl('aba.stl').translate(DESLOCA_ABA)
    h = ponto(PIVO, BRACO, ANG_FECHADO)
    braco = CrossSection.batch_hull([circulo(PIVO, 3.4), circulo(h, 2.6)])
    aba = aba + placa_xy(braco, *Z_BRACO_ABA)
    return aba - placa_xy(circulo(h, R_ARAME), -10, 5)


def servo():
    """MG90S simplificado: corpo, abas, ressalto do eixo e braco (para conferir e mostrar)."""
    ox, oy = O_SERVO
    x0, x1 = ox - EIXO_DA_PONTA, ox - EIXO_DA_PONTA + CORPO[0]
    zc = Z_TOPO_SERVO
    corpo = caixa(x0, x1, oy - CORPO[1] / 2, oy + CORPO[1] / 2, zc - CORPO[2], zc)
    za = zc - ABA_ABAIXO
    meio = (x0 + x1) / 2
    abas = caixa(meio - ABAS_COMPR / 2, meio + ABAS_COMPR / 2, oy - CORPO[1] / 2, oy + CORPO[1] / 2,
                 za - ABA_ESP, za)
    ressalto = gf.cilindro(ox, oy, 5.9, zc, zc + 4.0) + gf.cilindro(ox, oy, 2.4, zc + 4.0, zc + 5.7)
    return corpo + abas + ressalto


def braco_servo(ang):
    """Braco simples do servo (o de um lado so, que vem na caixa)."""
    h = ponto(O_SERVO, BRACO, ang)
    b = CrossSection.batch_hull([circulo(O_SERVO, 3.5), circulo(h, 2.3)])
    return placa_xy(b, -3.5, -2.0) + gf.cilindro(O_SERVO[0], O_SERVO[1], 3.5, -6.0, -2.0)


def varinha(ang):
    a = ponto(O_SERVO, BRACO, ang)
    b = ponto(PIVO, BRACO, ang)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    return Manifold.cylinder(L, 0.5, 0.5, 16).rotate((-90, 0, 0)).translate((a[0], a[1], Z_VARINHA))


def faz_suporte():
    """Suporte do servo: placa com janela para o corpo e pe parafusado na placa lateral."""
    ox, oy = O_SERVO
    x0 = ox - EIXO_DA_PONTA
    x1 = x0 + CORPO[0]
    meio = (x0 + x1) / 2
    base = caixa(meio - ABAS_COMPR / 2 - 1.0, FLANGE_X[1], oy - 8.0, oy + 7.5, *Z_SUP)
    base = base - caixa(x0 - 0.25, x1 + 0.25, oy - CORPO[1] / 2 - 0.25, oy + CORPO[1] / 2 + 0.25, -30, 0)
    flange = caixa(FLANGE_X[0], FLANGE_X[1], FLANGE_Y[0], FLANGE_Y[1], Z_SUP[0], 0.0)
    s = base + flange
    for x in (meio - FURO_ABAS / 2, meio + FURO_ABAS / 2):
        s = s - gf.cilindro(x, oy, 0.85, Z_SUP[0] - 1, Z_SUP[1] + 0.01)
    for x, y in PARAF_FLANGE:
        s = s - gf.cilindro(x, y, 2.2, Z_SUP[0] - 1, -6.5)
        s = s - gf.cilindro(x, y, 1.2, -7, 1)
    return s


def faz_placa_servo():
    """Placa lateral do usuario com dois furos-guia para o suporte (ou fure com broca de 1,6)."""
    p = le_stl('placa_lateral.stl')
    for x, y in PARAF_FLANGE:
        p = p - gf.cilindro(x, y, 0.85, -1, 3.5)
    return p


def faz_pe():
    """Pe do usuario com presilha em C embaixo: o tubo de cima do carro entra por baixo."""
    pe = le_stl('pe.stl')
    y0, y1 = PE_Y
    zc, xc = PE_Z_TUBO, PE_X
    meia = 5.25
    perfil = gf.secao([(xc - meia, zc + 6.0), (xc - meia, zc - 4.4), (xc - 4.4, zc - 5.25),
                       (xc + 4.4, zc - 5.25), (xc + meia, zc - 4.4), (xc + meia, zc + 6.0)])
    # perfil em (x, z) extrudado ao longo de y; girando -90 em x, (u, v, h) vai para
    # (u, h, -v), por isso o perfil e espelhado antes
    anel = perfil.mirror((0, 1)).extrude(y1 - y0).rotate((-90, 0, 0)).translate((0, y0, 0))
    pe = pe + anel
    tubo = Manifold.cylinder(100, R_CANAL, R_CANAL, 64).rotate((-90, 0, 0)).translate((xc, y0 - 20, zc))
    m = BOCA / 2
    # boca reta, so abre um pouco na ponta para o tubo entrar
    boca = gf.secao([(xc - m, zc), (xc + m, zc), (xc + m, zc - 3.6), (xc + m + 0.7, zc - 5.3),
                     (xc - m - 0.7, zc - 5.3), (xc - m, zc - 3.6)])
    boca = boca.mirror((0, 1)).extrude(100).rotate((-90, 0, 0)).translate((0, y0 - 20, 0))
    return pe - tubo - boca


def asa_simples():
    x0, x1, y0, y1 = ASA_FENDA
    return caixa(x0, x1, y0 - 1.0, y1 + 1.0, -120, 3.0)


# ---------------- previa ----------------
def previa(pecas):
    from PIL import Image, ImageDraw, ImageFont
    PRETO, CINZA, AZUL, LARANJA, METAL = ((0.12, 0.12, 0.13), (0.55, 0.56, 0.58), (0.10, 0.36, 0.86),
                                          (0.95, 0.55, 0.1), (0.75, 0.75, 0.78))
    try:
        fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
        fonte_p = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except OSError:
        fonte = fonte_p = ImageFont.load_default()
    W, H = 1000, 640
    p = pecas
    corta = caixa(-400, 0, -100, 200, -60, 10)   # so o pedaco perto da placa do servo

    def cena(ang_aba, com_placa=True):
        aba = gira_em(p['aba'], PIVO, ang_aba) ^ corta
        ang = ANG_FECHADO + ang_aba
        c = [(aba, PRETO, 0), (asa_simples() ^ corta, CINZA, 0), (p['suporte'], AZUL, 0),
             (servo(), (0.15, 0.15, 0.17), 0), (braco_servo(ang), (0.95, 0.95, 0.95), 0),
             (varinha(ang), METAL, 0.1)]
        if com_placa:
            c.append((p['placa'], PRETO, 0))
        return c

    vistas = []
    im, _ = gf.renderiza(cena(0), 150, -15, (W, H)); vistas.append((im, 'Por dentro, perto da placa do lado do servo'))
    im, _ = gf.renderiza(cena(0, False), 180, 0, (W, H)); vistas.append((im, 'De lado (sem a placa): DRS fechado'))
    im, _ = gf.renderiza(cena(ABRE, False), 180, 0, (W, H)); vistas.append((im, f'De lado (sem a placa): DRS aberto, {ABRE:.0f} graus'))
    im, _ = gf.renderiza(cena(0), 0, 0, (W, H)); vistas.append((im, 'Por fora: a placa esconde o mecanismo'))
    tubo = Manifold.cylinder(70, R_TUBO, R_TUBO, 48).rotate((-90, 0, 0)).translate((PE_X, 30, PE_Z_TUBO))
    de_pe = lambda m: m.rotate((-90, 0, 0))   # z do pe vira o 'para cima' da previa
    im, _ = gf.renderiza([(de_pe(p['pe']), PRETO, 0), (de_pe(tubo), METAL, 0)], -60, -20, (W, H))
    vistas.append((im, 'Pé com presilha em C no tubo de cima'))
    def no_canto(m, dx):
        g = gf.para_imprimir(m)
        b = g.bounding_box()
        return g.translate((dx - b[0], -b[1], 0)).rotate((-90, 0, 0))
    mesa = [(no_canto(p['suporte'], 0), AZUL, 0), (no_canto(p['pe'], 45), PRETO, 0)]
    im, _ = gf.renderiza(mesa, -25, -45, (W, H)); vistas.append((im, 'Na mesa: suporte e pé, sem suporte de impressão'))
    folha = Image.new('RGB', (3 * W, 2 * H + 120), (236, 234, 229))
    dr = ImageDraw.Draw(folha)
    dr.text((40, 30), 'Mini baja: aerofólio DRS, pé e servo', fill=(29, 31, 35), font=fonte)
    dr.text((40, 72), 'Servo MG90S embaixo da asa, varinha de arame de 1 mm até o bracinho da aba. '
            'Braços de 10 mm: a aba gira o mesmo ângulo do servo.', fill=(60, 62, 66), font=fonte_p)
    for i, (im, txt) in enumerate(vistas):
        x, y = (i % 3) * W, 120 + (i // 3) * H
        folha.paste(im, (x, y))
        dr.text((x + 40, y + H - 44), txt, fill=(29, 31, 35), font=fonte_p)
    folha.save(os.path.join(AQUI, 'previa_aerofolio.png'))


if __name__ == '__main__':
    pecas = {'aba': faz_aba(), 'suporte': faz_suporte(), 'placa': faz_placa_servo(), 'pe': faz_pe()}
    saidas = {'aerofolio_aba_com_braco.stl': pecas['aba'],
              'aerofolio_suporte_servo.stl': pecas['suporte'],
              'aerofolio_placa_lado_servo.stl': pecas['placa'],
              'aerofolio_pe.stl': pecas['pe']}   # em pe na mesa, boca do C para baixo
    for nome, m in saidas.items():
        s = gf.para_imprimir(m)
        assert s.status().name == 'NoError', nome
        gf.salva_stl(s, nome)
        bb = s.bounding_box()
        print(f'{nome}: {bb[3] - bb[0]:.1f} x {bb[4] - bb[1]:.1f} x {bb[5] - bb[2]:.1f} mm, '
              f'{len(m.decompose())} peca(s)')
    # conferencias, fechado e aberto
    asa = asa_simples()
    for nome, ang in (('fechado', 0.0), ('aberto', ABRE)):
        aba = gira_em(pecas['aba'], PIVO, ang)
        a = ANG_FECHADO + ang
        sv, br, va = servo(), braco_servo(a), varinha(a)
        print(nome, 'aba x placa', round((aba ^ pecas['placa']).volume(), 2),
              'aba x asa', round((aba ^ asa).volume(), 2),
              'braco x asa', round((br ^ asa).volume(), 2),
              'varinha x asa', round((va ^ asa).volume(), 2),
              'varinha x aba', round((va ^ aba).volume(), 2),
              'braco x aba', round((br ^ aba).volume(), 2))
    print('servo x suporte', round((servo() ^ pecas['suporte']).volume(), 2),
          'servo x asa', round((servo() ^ asa).volume(), 2),
          'servo x placa', round((servo() ^ pecas['placa']).volume(), 2),
          'suporte x placa', round((pecas['suporte'] ^ pecas['placa']).volume(), 2),
          'suporte x asa', round((pecas['suporte'] ^ asa).volume(), 2))
    previa(pecas)
    print('ok')
