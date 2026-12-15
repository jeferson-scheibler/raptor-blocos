"""Cubo e braco da direcao no eixo do motor de passo (STL, em mm).

Uso: python3 gera_motor.py   (precisa de manifold3d, numpy e Pillow; usa gera_fita.py)

Eixo em D do usuario: diametro 6,3 e 5,7 de lado a lado na parte com o chanfro (do redondo ao plano).
O cubo abraca o eixo (o plano do D impede de girar solto) e um parafuso M3 fecha uma fenda
e aperta tudo. Na ponta do braco um M4 e o pivo dos dois terminais de metal.

Eixos: z ao longo do eixo do motor (0 na face de baixo), x do eixo ate o pivo.
"""
import os

import numpy as np
from manifold3d import Manifold

import gera_fita as gf
from gera_fita import caixa, cilindro

SAIDA = os.path.dirname(os.path.abspath(__file__))

D_EIXO, LADO_D = 6.3, 5.7          # medidas do usuario
FOLGA = 0.12                       # folga do furo no eixo
R_EIXO = D_EIXO / 2 + FOLGA
Y_PLANO = -D_EIXO / 2 + LADO_D + 0.05      # plano do D (o redondo fica em -y)
R_CUBO = 9.0
ALT_CUBO = 14.0                    # comprimento do cubo no eixo (o eixo precisa ter pelo menos isso)
RAIO_BRACO = 25.0                  # eixo ate o pivo: define o curso da direcao
LARG_BRACO, ALT_BRACO = 11.0, 8.0
R_PIVO = 2.15                      # furo de 4,3 para o M4
ORELHA_X = -12.5                   # fenda e parafuso de aperto no lado de tras
X_M3 = -8.6
FENDA = 1.2


def cubo_e_braco():
    corpo = cilindro(0, 0, R_CUBO, 0, ALT_CUBO)
    corpo = corpo + caixa(ORELHA_X, -2, -7.0, 7.0, 0, ALT_CUBO)
    braco = Manifold.batch_hull([cilindro(0, 0, LARG_BRACO / 2, 0, ALT_BRACO),
                                 cilindro(RAIO_BRACO, 0, LARG_BRACO / 2, 0, ALT_BRACO)])
    corpo = corpo + braco
    # furo do eixo em D
    furo = cilindro(0, 0, R_EIXO, -1, ALT_CUBO + 1) ^ caixa(-10, 10, -10, Y_PLANO, -2, ALT_CUBO + 2)
    corpo = corpo - furo
    # fenda por tras e M3 de aperto atravessando as orelhas (cabeca e porca)
    corpo = corpo - caixa(ORELHA_X - 1, -R_EIXO + 0.5, -FENDA / 2, FENDA / 2, -1, ALT_CUBO + 1)
    z = ALT_CUBO / 2

    def ao_y(r, y0, y1, seg=48):
        return Manifold.cylinder(y1 - y0, r, r, seg).rotate((-90, 0, 0)).translate((X_M3, y0, z))
    corpo = corpo - ao_y(1.7, -8, 8)                       # furo de 3,4 para o M3
    corpo = corpo - ao_y(3.2, -8, -4.4)                    # cabeca do M3 de um lado
    porca = Manifold.cylinder(3.4, 3.3, 3.3, 6).rotate((-90, 0, 0)).translate((X_M3, 4.0, z))
    corpo = corpo - porca                                  # porca M3 sextavada do outro
    # pivo: furo de 4,3 e a cabeca do M4 sextavada embaixo (fica presa, so aperta a porca de cima)
    corpo = corpo - cilindro(RAIO_BRACO, 0, R_PIVO, -1, ALT_BRACO + 1)
    corpo = corpo - Manifold.cylinder(3.2, 4.1, 4.1, 6).translate((RAIO_BRACO, 0, -0.2))
    return corpo


def porca_m3():
    return Manifold.cylinder(2.8, 3.2, 3.2, 6)


if __name__ == '__main__':
    m = cubo_e_braco()
    m = m.translate((0, 0, -m.bounding_box()[2]))
    assert m.status().name == 'NoError' and len(m.decompose()) == 1
    gf.salva_stl(m, 'motor_cubo_braco.stl')
    print(np.round(np.subtract(m.bounding_box()[3:], m.bounding_box()[:3]), 1), round(m.volume() / 1000, 1), 'cm3')
    # previa: eixo D de aco, motor, bolt do pivo
    eixo = (cilindro(0, 0, D_EIXO / 2, -20, 16) ^ caixa(-10, 10, -10, -D_EIXO / 2 + LADO_D, -21, 17))
    motor = caixa(-28.5, 28.5, -28.5, 28.5, -76, -4)
    m4 = cilindro(RAIO_BRACO, 0, 2.0, -3, ALT_BRACO + 18) + cilindro(RAIO_BRACO, 0, 3.8, -3.2, 0)
    pecas = [(m, (0.88, 0.38, 0.05), 0), (eixo, (0.7, 0.72, 0.75), 0.1), (motor, (0.6, 0.62, 0.66), 0),
             (m4, (0.5, 0.52, 0.55), 0.1)]
    from PIL import Image
    vistas = [gf.renderiza(pecas, a, i, (800, 640))[0] for a, i in ((-30, -25), (0, -89), (90, 0))]
    img = Image.new('RGB', (2400, 640))
    for k, im in enumerate(vistas):
        img.paste(im, (k * 800, 0))
    img.save(os.path.join(SAIDA, 'previa_motor.png'))
