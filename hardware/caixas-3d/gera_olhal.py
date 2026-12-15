"""Olhal da ponta das duas barras roscadas, do lado do motor (STL, em mm).

Uso: python3 gera_olhal.py   (precisa de manifold3d, numpy e Pillow; usa gera_fita.py e gera_motor.py)

Uma peca so, imprime 2. O olhal (4 mm de espessura) gira no M4 do pivo do braco. No corpo, uma porca
M4 sextavada fica presa num bolso aberto por cima; a barra roscada passa pelo corpo e rosqueia
nessa porca (a rosca nao depende do plastico) e uma segunda porca M4 do lado de fora trava o ajuste.

As duas barras saem em lados opostos do pivo: uma peca vai com o olhal por baixo (sobre o braco)
e a outra de cabeca para baixo, com o olhal por cima da primeira.

Eixos da peca: x para o corpo (o olhal fica na origem, o corpo vai para -x), z para cima na impressao.
"""
import os

import numpy as np
from manifold3d import Manifold

import gera_fita as gf
import gera_motor as gm
from gera_fita import caixa, cilindro

SAIDA = os.path.dirname(os.path.abspath(__file__))

ESP_OLHAL = 4.0
R_OLHAL = 6.5
R_FURO = 2.15                      # furo de 4,3 para o M4 do pivo
LARG, ALT = 12.0, 11.0             # corpo
COMP = 30.0                        # do pivo ate a ponta de fora
EIXO_Z = ALT / 2                   # barra no meio do corpo
R_BARRA = 2.15                     # furo de 4,3: a barra roscada passa solta
PORCA_AF, PORCA_ESP = 7.0 + 0.3, 3.2 + 0.3
X_PORCA = -(COMP - 9.0)            # bolso da porca, a 9 mm da ponta


def em_x(pts_zy, x0, x1):
    return gf.secao([(-z, y) for z, y in pts_zy]).extrude(x1 - x0).rotate((0, 90, 0)).translate((x0, 0, 0))


def olhal():
    plano = cilindro(0, 0, R_OLHAL, 0, ESP_OLHAL)
    # pescoco baixo (so 4 mm) ate fora do raio do outro olhal, so depois o corpo alto sobe
    pescoco = caixa(-R_OLHAL - 1.0, 0, -LARG / 2, LARG / 2, 0, ESP_OLHAL)
    corpo = caixa(-COMP, -R_OLHAL - 3.0, -LARG / 2, LARG / 2, 0, ALT)
    ponte = Manifold.batch_hull([caixa(-R_OLHAL - 1.1, -R_OLHAL - 1.0, -LARG / 2, LARG / 2, 0, ESP_OLHAL),
                                 caixa(-R_OLHAL - 3.1, -R_OLHAL - 3.0, -LARG / 2, LARG / 2, 0, ALT)])
    m = plano + pescoco + corpo + ponte
    m = m - cilindro(0, 0, R_FURO, -1, ALT + 1)
    # furo da barra, de ponta a ponta do corpo, no meio da altura
    m = m - Manifold.cylinder(COMP, R_BARRA, R_BARRA, 48).rotate((0, -90, 0)).translate((0, 0, EIXO_Z))
    # bolso da porca: sextavado com as pontas para cima e para baixo, aberto por cima para a porca cair
    r = PORCA_AF / 2 / np.cos(np.radians(30))
    hexa = [(EIXO_Z + r * np.cos(np.radians(a)), r * np.sin(np.radians(a))) for a in range(0, 360, 60)]
    m = m - em_x(hexa, X_PORCA, X_PORCA + PORCA_ESP)
    m = m - caixa(X_PORCA, X_PORCA + PORCA_ESP, -PORCA_AF / 2, PORCA_AF / 2, EIXO_Z, ALT + 1)
    return m


if __name__ == '__main__':
    m = olhal()
    assert m.status().name == 'NoError' and len(m.decompose()) == 1
    gf.salva_stl(m, 'motor_olhal_haste.stl')
    print(np.round(np.subtract(m.bounding_box()[3:], m.bounding_box()[:3]), 1), round(m.volume() / 1000, 1), 'cm3')
    # montagem de teste no braco
    arm = gm.cubo_e_braco()
    px = gm.RAIO_BRACO
    topo = gm.ALT_BRACO
    # A: olhal por baixo, barra para +y.  B: de cabeca para baixo, olhal por cima de A, barra para -y
    a = m.translate((0, 0, topo)).rotate((0, 0, -90), ) if False else m.translate((0, 0, topo))
    a = a.rotate((0, 0, -90)).translate((px, 0, 0)) if False else None
    def coloca(peca, giro, z0, flip):
        p = peca.rotate((180, 0, 0)).translate((0, 0, ESP_OLHAL)) if flip else peca
        return p.translate((0, 0, z0)).rotate((0, 0, giro)).translate((px, 0, 0))
    A = coloca(m, -90, topo, False)
    B = coloca(m, 90, topo + ESP_OLHAL, True)
    print('A x B', round((A ^ B).volume(), 3), 'A x braco', round((A ^ arm).volume(), 3), 'B x braco', round((B ^ arm).volume(), 3))
    haste_a = cilindro(0, 0, 2.0, 0, 40).rotate((0, 0, 0))
    barras = []
    for giro, z in ((-90, topo + EIXO_Z), (90, topo + ESP_OLHAL - EIXO_Z)):
        b = Manifold.cylinder(70, 2.0, 2.0, 24).rotate((0, -90, 0)).translate((-9.0, 0, z))
        barras.append(b.rotate((0, 0, giro)).translate((px, 0, 0)))
    m4 = cilindro(px, 0, 2.0, -3, topo + 2 * ESP_OLHAL + 7) + cilindro(px, 0, 3.8, -3.2, 0)
    from PIL import Image
    pecas = [(arm, (0.45, 0.46, 0.5), 0), (A, (0.88, 0.38, 0.05), 0), (B, (0.95, 0.6, 0.15), 0), (m4, (0.7, 0.72, 0.75), 0.1)]
    pecas += [(b, (0.7, 0.72, 0.75), 0.1) for b in barras]
    vistas = [gf.renderiza(pecas, g, i, (800, 640))[0] for g, i in ((-35, -30), (0, -89), (60, -15))]
    img = Image.new('RGB', (2400, 640))
    for k, im in enumerate(vistas):
        img.paste(im, (k * 800, 0))
    img.save(os.path.join(SAIDA, 'previa_olhal.png'))
