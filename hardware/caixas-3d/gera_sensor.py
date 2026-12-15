"""Case do sensor de distancia VL53L3CX da frente (STL, em mm).

Uso: python3 gera_sensor.py   (precisa de manifold3d, numpy e Pillow; usa gera_fita.py)

Placa do usuario: 18 x 15 mm, conector de 6 pinos em angulo reto numa borda de 18 mm,
coberto com termo-retratil; o cabo sai para tras. A placa fica em pe, de frente para a
rua, com o conector embaixo. Eixos: x largura, y para cima, z de tras (0) para a frente.

Duas pecas: corpo (com a presilha em C do tubo de 6,5 mm, igual a das barras de LED) e
moldura da frente (janela em funil, sem tampa: o laser do sensor nao pode passar por
plastico). Dois parafusos M2 x 10 prendem a moldura e seguram a placa pelas bordas.
"""
import os

from manifold3d import CrossSection, Manifold

import gera_fita as gf
from gera_fita import caixa, cilindro, prisma, ao_longo_y, ao_longo_y_perfil

SAIDA = os.path.dirname(os.path.abspath(__file__))

# ---------------- placa e conector ----------------
PLACA = (18.0, 15.0, 1.6)
FOLGA = 0.3
BOLSO = (PLACA[0] + 2 * FOLGA, PLACA[1] + 2 * FOLGA)
PLUGUE_LARG, PLUGUE_ALT = 17.0, 9.0   # termo-retratil do conector, com folga (estimado da foto)

# ---------------- camadas ----------------
Z_PLACA = 10.5                         # costas da placa
Z_CORPO = Z_PLACA + PLACA[2] + 0.2     # frente do corpo: a moldura apoia aqui
ESP_MOLD = 3.0                         # moldura da frente
ALIVIO = 0.8                           # rebaixo da moldura sobre os componentes da placa
BORDA = 1.3                            # faixa da borda da placa que a moldura aperta

# janela: retangulo na face da placa, abre em funil para a frente
JANELA = (13.0, 10.5, -1.5)            # largura, altura, centro em y
FUNIL = 1.4                            # cada lado abre 1,4 mm a mais na frente (cerca de 25 graus)

# ---------------- presilha ----------------
ANGULO_TUBO = 60.0                     # tubo deitado para tras: angulo com o chao, de lado
SOBE = 3.0                             # sensor olha um pouco para cima para nao ver o chao
R_CANAL = gf.TUBO_D / 2 + 0.1
R_C = R_CANAL + gf.PAREDE_C
Z_C = R_C
ALTURA_C = 16.0
BOCA_C = gf.BOCA_C

# silhueta de frente: sextavado com os cantos de cima chanfrados
CONTORNO = [(-14.5, -10.5), (14.5, -10.5), (14.5, 6.5), (10.5, 10.5), (-10.5, 10.5), (-14.5, 6.5)]
X_C = -14.5 - R_CANAL - 1.0
PARAFUSOS = [(-12.0, -6.5), (12.0, -6.5)]
DENTES = [[(x0, 10.0), (x0 + 5.0, 12.6), (x0 + 5.0, 10.0)] for x0 in (-9.0, -2.5, 4.0)]


def deita(m):
    """Deita para tras em volta do centro do tubo. Somando SOBE, o tubo fica a
    ANGULO_TUBO do chao com a frente do sensor inclinada para cima."""
    giro = 90.0 - (ANGULO_TUBO + SOBE)
    return m.translate((0, 0, -Z_C)).rotate((-giro, 0, 0)).translate((0, 0, Z_C))


def presilha():
    y0, y1 = -ALTURA_C / 2, ALTURA_C / 2
    anel = ao_longo_y(R_C, y0, y1, 0, Z_C) + caixa(0, 6.0, y0, y1, 0, 2 * R_C)
    furo = ao_longo_y(R_CANAL, -30, 30, 0, Z_C)
    meia = BOCA_C / 2
    boca = ao_longo_y_perfil([(0, Z_C - meia), (-R_C - 1, Z_C - meia - 1.6),
                              (-R_C - 1, Z_C + meia + 1.6), (0, Z_C + meia)])
    anel = deita(anel - boca) ^ caixa(-30, 30, -30, 30, 0, Z_CORPO)
    return anel.translate((X_C, 0, 0)), deita(furo).translate((X_C, 0, 0))


def faz_corpo():
    anel, furo = presilha()
    corpo = prisma(CONTORNO, 0, Z_CORPO) + anel
    cortes = [
        # bolso da placa
        caixa(-BOLSO[0] / 2, BOLSO[0] / 2, -BOLSO[1] / 2, BOLSO[1] / 2, Z_PLACA, Z_CORPO + 1),
        # espaco atras da placa para as soldas
        caixa(-BOLSO[0] / 2 + 1.2, BOLSO[0] / 2 - 1.2, -BOLSO[1] / 2 + 1.2, BOLSO[1] / 2 - 1.2,
              Z_PLACA - 2.0, Z_PLACA + 0.01),
        # canal do conector: sai para tras e para baixo, a placa entra pela frente com o cabo
        caixa(-PLUGUE_LARG / 2, PLUGUE_LARG / 2, -20, -BOLSO[1] / 2 + PLUGUE_ALT,
              -1, Z_PLACA + 0.01),
        furo,
    ]
    for x, y in PARAFUSOS:
        cortes.append(cilindro(x, y, gf.R_PILOTO, 3.0, 30))
    for c in cortes:
        corpo = corpo - c
    return corpo


def faz_moldura():
    z0, z1 = Z_CORPO, Z_CORPO + ESP_MOLD
    m = prisma(CONTORNO, z0, z1)
    for d in DENTES:
        m = m + prisma(d, z0, z1)
    # rebaixo por dentro: aperta so a borda da placa
    m = m - caixa(-PLACA[0] / 2 + BORDA, PLACA[0] / 2 - BORDA, -PLACA[1] / 2 + BORDA,
                  PLACA[1] / 2 - BORDA, z0 - 1, z0 + ALIVIO)
    # janela em funil
    w, h, cy = JANELA
    base = CrossSection.square((w, h)).translate((-w / 2, cy - h / 2))
    escala = ((w + 2 * FUNIL) / w, (h + 2 * FUNIL) / h)
    funil = Manifold.extrude(base.translate((0, -cy)), ESP_MOLD + 0.02, scale_top=escala)
    m = m - funil.translate((0, cy, z0 - 0.01))
    # frisos inclinados na lateral, mesmo estilo das barras
    for x in (-13.0, -11.0):
        m = m - prisma([(x, -9.0), (x + 0.9, -9.0), (x + 3.4, 4.0), (x + 2.5, 4.0)], z1 - 0.6, z1 + 1)
    for x, y in PARAFUSOS:
        m = m - cilindro(x, y, gf.R_FURO_LENTE, 0, 50)
        m = m - cilindro(x, y, gf.R_CABECA, z1 - 1.3, 50)
    return m


def placa_sensor():
    pcb = caixa(-PLACA[0] / 2, PLACA[0] / 2, -PLACA[1] / 2, PLACA[1] / 2, Z_PLACA, Z_PLACA + PLACA[2])
    chip = caixa(-2.2, 2.2, -4.2, -1.8, Z_PLACA + PLACA[2], Z_PLACA + PLACA[2] + 0.9)
    plugue = caixa(-7.8, 7.8, -PLACA[1] / 2, -PLACA[1] / 2 + 8.0, -25, Z_PLACA)
    return pcb, chip, plugue


def previa(corpo, mold):
    from PIL import Image, ImageDraw, ImageFont
    AZUL, PCB, PRETO, CHIP = (0.10, 0.36, 0.86), (0.12, 0.12, 0.16), (0.08, 0.08, 0.09), (0.45, 0.42, 0.3)
    pcb, chip, plugue = placa_sensor()
    try:
        fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
        fonte_p = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except OSError:
        fonte = fonte_p = ImageFont.load_default()
    W, H = 1000, 620
    dentro = [(pcb, PCB, 0), (chip, CHIP, 0.1), (plugue, PRETO, 0)]
    vistas = []
    im, _ = gf.renderiza([(corpo, AZUL, 0), (mold, AZUL, 0)] + dentro, -30, -16, (W, H))
    vistas.append((im, 'Montada'))
    im, _ = gf.renderiza([(corpo, AZUL, 0), (mold, AZUL, 0), (pcb, PCB, 0), (chip, CHIP, 0.1)], 0, 0, (W, H))
    vistas.append((im, 'De frente: janela aberta, sem tampa'))
    im, _ = gf.renderiza([(corpo, AZUL, 0)], 180 + 30, -40, (W, H))
    vistas.append((im, 'Costas e baixo: canal do conector'))
    sobe = 12.0
    pecas = [(corpo, AZUL, 0)] + [(p.translate((0, 0, sobe)), c, e) for p, c, e in dentro[:2]]
    pecas += [(plugue.translate((0, 0, sobe)), PRETO, 0), (mold.translate((0, 0, 2.4 * sobe)), AZUL, 0)]
    im, _ = gf.renderiza(pecas, -30, -26, (W, H))
    vistas.append((im, 'Explodida: a placa entra pela frente com o cabo'))
    _, furo = presilha()
    tubo = deita(ao_longo_y(gf.TUBO_D / 2, -45, 45, 0, Z_C, 48)).translate((X_C, 0, 0))
    im, _ = gf.renderiza([(tubo, (0.13, 0.13, 0.14), 0), (corpo, AZUL, 0), (mold, AZUL, 0)], 80, -6, (W, H))
    vistas.append((im, f'De lado: tubo a {ANGULO_TUBO:.0f} graus, sensor {SOBE:.0f} graus para cima'))
    mesa = [(gf.para_imprimir(corpo).translate((-20, 0, 0)), AZUL, 0),
            (gf.para_imprimir(mold, True).translate((20, 0, 0)), AZUL, 0)]
    im, _ = gf.renderiza(mesa, -20, -50, (W, H))
    vistas.append((im, 'Na mesa da impressora'))
    folha = Image.new('RGB', (3 * W, 2 * H + 120), (236, 234, 229))
    dr = ImageDraw.Draw(folha)
    dr.text((40, 30), 'Mini baja: case do sensor de distância', fill=(29, 31, 35), font=fonte)
    dr.text((40, 72), 'Placa de 18 x 15 mm. Corpo e moldura em PLA azul, '
            'presilha em C para o tubo de 6,5 mm. Parafusos M2 x 10.', fill=(60, 62, 66), font=fonte_p)
    for i, (im, txt) in enumerate(vistas):
        x, y = (i % 3) * W, 120 + (i // 3) * H
        folha.paste(im, (x, y))
        dr.text((x + 40, y + H - 44), txt, fill=(29, 31, 35), font=fonte_p)
    folha.save(os.path.join(SAIDA, 'previa_sensor.png'))


if __name__ == '__main__':
    corpo, mold = faz_corpo(), faz_moldura()
    pecas = {'corpo_esquerda': corpo, 'moldura': mold, 'corpo_direita': corpo.mirror((1, 0, 0))}
    for nome, p in pecas.items():
        s = gf.para_imprimir(p, virar=(nome == 'moldura'))   # moldura de cara na mesa
        assert s.status().name == 'NoError', nome
        gf.salva_stl(s, f'sensor_{nome}.stl')
        bb = s.bounding_box()
        print(f'sensor_{nome}.stl: {bb[3] - bb[0]:.1f} x {bb[4] - bb[1]:.1f} x {bb[5] - bb[2]:.1f} mm')
    pcb, chip, plugue = placa_sensor()
    for k, p in (('placa', pcb), ('chip', chip), ('plugue', plugue)):
        print(k, 'x corpo', round((p ^ corpo).volume(), 3), 'x moldura', round((p ^ mold).volume(), 3))
    print('corpo x moldura', round((corpo ^ mold).volume(), 3))
    previa(corpo, mold)
    print('ok')
