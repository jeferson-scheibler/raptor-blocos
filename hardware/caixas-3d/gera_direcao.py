"""Direcao do mini baja: terminal que encaixa no pino de esfera da roda (STL, em mm).

Uso: python3 gera_direcao.py   (precisa de manifold3d, numpy e Pillow; usa gera_fita.py)

Pino da roda, medido pelo usuario: esfera de 7,3 mm, pescoco de 4 mm, 10 mm do topo
da esfera ate a porca. O terminal e um copo que entra de cima na esfera por pressao.
Um rasgo divide a boca em duas metades que abrem um pouco na hora de encaixar, entao
o plastico nao precisa esticar. A barra e uma barra roscada M4, a mesma rosca do
terminal de metal do lado do motor; ela rosqueia no furo do braco e, girando, regula
o comprimento.

Por enquanto so o teste de encaixe: 3 terminais com a boca de 6,5, 6,8 e 7,1 mm,
marcados com 1, 2 e 3 riscos em cima.

Eixos: z para cima (0 no centro da esfera), x ao longo da barra.
"""
import os

from manifold3d import Manifold

import gera_fita as gf
from gera_fita import caixa, cilindro

SAIDA = os.path.dirname(os.path.abspath(__file__))

# ---------------- pino de esfera ----------------
ESFERA_D = 7.3
PESCOCO_D = 4.0
ALTURA_LIVRE = 10.0                      # topo da esfera ate a porca

# ---------------- terminal ----------------
R_CAV = ESFERA_D / 2 + 0.15              # copo por dentro
R_CORPO = 5.6
Z_BAIXO = -3.4                           # boca do copo; a porca fica 6,35 - 3,4 = 2,95 abaixo
RASGO = 0.8                              # rasgo que divide a boca
R_BRACO = 3.8
Z_BRACO = Z_BAIXO + R_BRACO              # braco apoia na mesa junto com a boca
BRACO_X = (3.0, 15.0)
R_ROSCA = 1.8                            # furo de 3,6 mm: a barra M4 abre a rosca no plastico (3,4 era dificil de rosquear)
ROSCA_X0 = 5.5
BOCAS = [6.8, 6.95, 7.1]                 # boca de baixo, do mais justo ao mais solto (6,5 quebrou ao encaixar)
R_PONTA = 4.8                            # raio de fora na boca: parede fina e comprida flexiona sem quebrar
Z_RASGO = 2.2                            # os rasgos sobem ate aqui (antes 0,6): petalas mais compridas


def terminal(boca):
    corpo = Manifold.batch_hull([cilindro(0, 0, R_PONTA, Z_BAIXO, Z_BAIXO + 0.01), cilindro(0, 0, R_CORPO, 0.0, 2.0),
                                 Manifold.sphere(R_CORPO, 64)])
    corpo = corpo ^ caixa(-20, 20, -20, 20, Z_BAIXO, 20)
    braco = Manifold.cylinder(BRACO_X[1] - BRACO_X[0], R_BRACO, R_BRACO, 48).rotate((0, 90, 0))
    braco = braco.translate((BRACO_X[0], 0, Z_BRACO))
    m = corpo + braco
    m = m - Manifold.sphere(R_CAV, 64)
    rb = boca / 2
    # boca com chanfro de entrada; o chanfro tambem deixa a roda virar sem o pescoco bater
    m = m - Manifold.cylinder(-Z_BAIXO + 0.01, rb, rb, 48).translate((0, 0, Z_BAIXO - 0.005))
    m = m - Manifold.cylinder(1.2, rb + 1.0, rb, 48).translate((0, 0, Z_BAIXO - 0.01))
    # rasgo no plano y-z: a boca vira duas metades que abrem; o braco fica inteiro
    # rasgos: um no plano y-z e outro para tras (-x): a metade de tras vira 2 petalas que abrem; o lado do braco fica rigido
    m = m - caixa(-RASGO / 2, RASGO / 2, -10, 10, Z_BAIXO - 1, Z_RASGO)
    m = m - caixa(-10, 0, -RASGO / 2, RASGO / 2, Z_BAIXO - 1, Z_RASGO)
    m = m - Manifold.cylinder(BRACO_X[1] - ROSCA_X0 + 1, R_ROSCA, R_ROSCA, 32).rotate((0, 90, 0)).translate((ROSCA_X0, 0, Z_BRACO))
    return m


def marca(m, n):
    """n riscos em cima do braco para saber qual e qual."""
    for i in range(n):
        x = 8.0 + 2.0 * i
        m = m - caixa(x - 0.4, x + 0.4, -2.0, 2.0, Z_BRACO + R_BRACO - 0.5, Z_BRACO + R_BRACO + 1)
    return m


def pino():
    zc = ALTURA_LIVRE - ESFERA_D / 2      # centro da esfera acima da porca
    p = Manifold.sphere(ESFERA_D / 2, 48) + cilindro(0, 0, PESCOCO_D / 2, -zc, 0)
    porca = cilindro(0, 0, 4.0, -zc - 3.0, -zc)
    return p, porca


def previa(pecas):
    from PIL import Image, ImageDraw, ImageFont
    AZUL, METAL, PRETO = (0.10, 0.36, 0.86), (0.55, 0.55, 0.57), (0.1, 0.1, 0.11)
    def em_pe(m):
        return m.rotate((-90, 0, 0))     # o renderizador usa y para cima
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
    fp = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    W, H = 1000, 640
    p, porca = pino()
    t = pecas[1]
    vistas = []
    im, _ = gf.renderiza([(em_pe(t), AZUL, 0), (em_pe(p), METAL, 0.2), (em_pe(porca), PRETO, 0)], -35, -20, (W, H))
    vistas.append((im, 'Encaixado no pino da roda'))
    corte = caixa(-20, 20, -20, 0, -20, 20)
    im, _ = gf.renderiza([(em_pe(t - corte), AZUL, 0), (em_pe(p - corte), METAL, 0.2),
                          (em_pe(porca - corte), PRETO, 0)], 0, 0, (W, H))
    vistas.append((im, 'Em corte: o copo abraça a esfera, a boca é mais estreita'))
    im, _ = gf.renderiza([(em_pe(t), AZUL, 0)], 20, -65, (W, H))
    vistas.append((im, 'Por baixo: o rasgo deixa a boca abrir'))
    mesa = [(em_pe(m.translate((0, 16.0 * (i - 1), 0))), AZUL, 0) for i, m in enumerate(pecas)]
    im, _ = gf.renderiza(mesa, -30, -35, (W, H))
    vistas.append((im, 'Os 3 de teste: boca 6,8, 6,95 e 7,1 mm (1, 2 e 3 riscos)'))
    folha = Image.new('RGB', (2 * W, 2 * H + 120), (236, 234, 229))
    dr = ImageDraw.Draw(folha)
    dr.text((40, 30), 'Mini baja: terminal da direção, teste de encaixe', fill=(29, 31, 35), font=f)
    dr.text((40, 72), 'Esfera de 7,3 mm, pescoço de 4 mm. Barra roscada M4 no braço do terminal.',
            fill=(60, 62, 66), font=fp)
    for i, (im, txt) in enumerate(vistas):
        x, y = (i % 2) * W, 120 + (i // 2) * H
        folha.paste(im, (x, y))
        dr.text((x + 40, y + H - 44), txt, fill=(29, 31, 35), font=fp)
    folha.save(os.path.join(SAIDA, 'previa_direcao.png'))


if __name__ == '__main__':
    pecas = [marca(terminal(b), i + 1) for i, b in enumerate(BOCAS)]
    mesa = None
    for i, m in enumerate(pecas):
        assert m.status().name == 'NoError'
        assert len(m.decompose()) == 1, 'peca solta'
        # deitado: eixo do copo e eixo do braco horizontais (as petalas dobram ao longo das camadas)
        q = m.rotate((90, 0, 0))
        q = q.translate((0, 0, -q.bounding_box()[2])).translate((0, 16.0 * i, 0))
        mesa = q if mesa is None else mesa + q
    gf.salva_stl(mesa, 'direcao_teste_terminais.stl')
    p, porca = pino()
    print('terminal x esfera', round((pecas[1] ^ p).volume(), 3))
    esf = Manifold.sphere(ESFERA_D / 2, 48)
    for ang in (15, 20, 25, 30):
        pesc = cilindro(0, 0, PESCOCO_D / 2, -8, 0).rotate((ang, 0, 0)) - esf
        print(f'pescoco inclinado {ang} graus x terminal', round((pecas[1] ^ pesc).volume(), 3),
              '(pelo rasgo)', round((pecas[1] ^ cilindro(0, 0, PESCOCO_D / 2, -8, 0).rotate((0, ang, 0)) - esf).volume(), 3))
    for b, t in zip(BOCAS, pecas):
        print(f'boca {b}: esfera puxada 0,3 / 1 / 2 mm para baixo bate',
              [round((t ^ esf.translate((0, 0, -d))).volume(), 2) for d in (0.3, 1, 2)], 'mm3')
    bb = pecas[0].bounding_box()
    print('terminal', [round(v, 1) for v in bb], 'folga ate a porca',
          round(ALTURA_LIVRE - ESFERA_D / 2 + Z_BAIXO, 2))
    previa(pecas)
    print('ok')
