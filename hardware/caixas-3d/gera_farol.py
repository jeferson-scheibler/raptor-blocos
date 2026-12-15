"""Suporte do farol principal (projetor de moto) preso no tubo, em mm.

Uso: python3 gera_farol.py   (precisa de manifold3d, numpy e Pillow; usa gera_fita.py)

Eixos: z para a frente (direcao do facho), y para cima, x para o lado.
Origem no meio dos dois furos M4 laterais do farol.

Pecas: garfo (segura o farol pelos 2 M4 e deixa regular a altura do facho),
bracadeira em duas metades na haste a 45 graus (2 M3 x 12 e 1 M4 de giro) e aro frontal olhar de raptor.
"""
import os

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

import gera_fita as gf

SAIDA = os.path.dirname(os.path.abspath(__file__))

# ---------------- farol (medidas do usuario; o resto estimado pelas fotos) ----------------
D_CORPO, D_ARO = 58.8, 56.4        # corpo preto na parte grossa e aro de aluminio
Z_LENTE = 36.0                     # do centro do parafuso ate a ponta da lente
Z_ALUM = (15.0, 28.0)              # estimado
Z_ALETAS = -21.0                   # estimado
Z_FUNDO = -59.0                    # estimado
LARG_BOSS = 58.8                   # de um ressalto M4 ao outro (medido pelo usuario)
D_BOSS = 12.0

# ---------------- montagem no tubo ----------------
D_TUBO = 6.5
ESP_BRACO = 6.0


def secao(p):
    return gf.secao(p)


def em_z(cs, z0, z1):
    return cs.extrude(z1 - z0).translate((0, 0, z0))


def em_x(pts_zy, x0, x1):
    """Prisma ao longo de x a partir de um perfil (z, y)."""
    return secao([(-z, y) for z, y in pts_zy]).extrude(x1 - x0).rotate((0, 90, 0)).translate((x0, 0, 0))


def cil_z(r0, r1, z0, z1, seg=96):
    return Manifold.cylinder(z1 - z0, r0, r1, seg).translate((0, 0, z0))


def cil_x(r, x0, x1, y=0.0, z=0.0, seg=48):
    return Manifold.cylinder(x1 - x0, r, r, seg).rotate((0, 90, 0)).translate((x0, y, z))


def cil_y(r, y0, y1, x=0.0, z=0.0, seg=48):
    return Manifold.cylinder(y1 - y0, r, r, seg).rotate((-90, 0, 0)).translate((x, y0, z))


def farol():
    """Modelo do projetor, so para a previa e para conferir folgas."""
    corpo = (cil_z(23.0, 26.5, Z_FUNDO + 9, Z_ALETAS) + cil_z(21.0, 21.0, Z_FUNDO, Z_FUNDO + 9.1)
             + cil_z(D_CORPO / 2, D_CORPO / 2, Z_ALETAS, Z_ALUM[0]))
    for z in np.arange(Z_ALETAS + 5, Z_ALUM[0] - 3, 5.0):
        corpo = corpo - (cil_z(32, 32, z, z + 1.2) - cil_z(D_CORPO / 2 - 1.2, D_CORPO / 2 - 1.2, z - 1, z + 3))
    for s in (1, -1):
        x0, x1 = sorted((s * 25.0, s * LARG_BOSS / 2))
        corpo = corpo + cil_x(D_BOSS / 2, x0, x1)
        x0, x1 = sorted((s * 24.0, s * 40.0))
        corpo = corpo - cil_x(1.7, x0, x1)
    alum = cil_z(D_ARO / 2, D_ARO / 2, Z_ALUM[0], Z_ALUM[1] - 3) + cil_z(D_ARO / 2, D_ARO / 2 - 2, Z_ALUM[1] - 3.01, Z_ALUM[1])
    lente = (Manifold.sphere(17.0, 96).scale((1, 1, (Z_LENTE - Z_ALUM[1]) / 17.0)).translate((0, 0, Z_ALUM[1]))
             ^ cil_z(20, 20, Z_ALUM[1] - 0.01, 60))
    return corpo, alum - lente, lente


# ---------------- garfo ----------------
X_IN = LARG_BOSS / 2 + 0.3
X_OUT = X_IN + ESP_BRACO
Y_PONTE = -(D_CORPO / 2 + 4.0)     # topo da travessa de baixo
ESP_LING = 6.0
Z_GIRO = -36.0                     # parafuso de giro, atras do garfo
ANG_HASTE = 45.0                   # haste subindo para tras (medido pelo usuario)
COMP_SELA, LARG_SELA = 30.0, 26.0  # trecho livre da haste: 32 mm
X_G = 44.0                         # haste para o lado de fora (+x no farol esquerdo)
ROLO = 45.0                        # giro da bracadeira em volta da haste
Y_TUBO = -X_G                      # 45 graus visto de frente: mesmo tanto para baixo e para o lado
Y_BASE = Y_TUBO + 18.0             # topo da bracadeira, onde a lingueta apoia
X_PAR = 8.0                        # parafusos M3 de cada lado do tubo


def garfo():
    # bracos: olhal redondo no parafuso e pe largo e inclinado embaixo
    contorno = [(10.0 * np.cos(a), 10.0 * np.sin(a)) for a in np.linspace(0.0, np.pi, 24)]
    contorno += [(-10.5, -6), (-18.0, Y_PONTE + 6), (-18.0, Y_PONTE - 7), (5.0, Y_PONTE - 7),
                 (9.5, Y_PONTE + 6), (10.0, -8)]
    janela = [(-5.0, -13), (4.0, -13), (7.0, Y_PONTE + 6), (-11.0, Y_PONTE + 6)]
    g = Manifold()
    for s in (1, -1):
        x0, x1 = sorted((s * X_IN, s * X_OUT))
        braco = em_x(contorno, x0, x1) - em_x(janela, x0 - 1, x1 + 1)
        braco = braco - cil_x(2.2, x0 - 1, x1 + 1)
        # rebaixo para a cabeca do M4
        fora = sorted((s * (X_OUT - 3.0), s * (X_OUT + 1)))
        braco = braco - cil_x(4.2, *fora)
        g = g + braco
    ponte = gf.caixa(-X_OUT, X_OUT, Y_PONTE - 7, Y_PONTE, -18, 5)
    # fundo da travessa curvo, acompanhando o corpo do farol
    ponte = ponte - cil_z(D_CORPO / 2 + 1.2, D_CORPO / 2 + 1.2, -40, 40)
    g = g + ponte
    # braco a 45 graus para fora; a lingueta encosta no topo da bracadeira (M4 de giro)
    olho = inclina(cil_y(10, Y_BASE, Y_BASE + ESP_LING, 0, Z_GIRO))
    raiz = gf.caixa(X_IN, X_OUT, Y_PONTE - 7, -16.0, -17.0, -10.0)
    braco = Manifold.batch_hull([raiz, olho])
    braco = braco - inclina(gf.caixa(-16, 16, Y_BASE - 40, Y_BASE, Z_GIRO - 24, Z_GIRO + 24))
    braco = braco - cil_z(D_CORPO / 2 + 1.2, D_CORPO / 2 + 1.2, -40, 40)
    g = g + braco
    g = g - inclina(cil_y(5.6, Y_BASE + ESP_LING, Y_BASE + 30, 0, Z_GIRO))     # porca e chave
    return g - inclina(cil_y(2.2, Y_BASE - 5, Y_BASE + 20, 0, Z_GIRO))


def inclina(m):
    """Leva a bracadeira (montada reta) para o lugar: rolada 45 graus em volta da haste e para fora."""
    m = m.translate((0, -Y_TUBO, -Z_GIRO)).rotate((-ANG_HASTE, 0, 0)).rotate((0, 0, ROLO))
    return m.rotate((ANG_HASTE, 0, 0)).translate((X_G, Y_TUBO, Z_GIRO))


# ---------------- bracadeira na haste inclinada ----------------
def no_tubo(m):
    """Do sistema do tubo (eixo z) para o do farol: descendo para a frente."""
    return m.rotate((ANG_HASTE, 0, 0)).translate((0, Y_TUBO, Z_GIRO))


def haste(r, z0=-48, z1=45):
    return inclina(no_tubo(cil_z(r, r, z0, z1)))


def furo_tubo():
    return no_tubo(cil_z(D_TUBO / 2, D_TUBO / 2, -60, 60))


def bracadeira():
    """Metade de cima: topo plano e nivelado, onde o garfo gira."""
    meia = no_tubo(gf.caixa(-LARG_SELA / 2, LARG_SELA / 2, 0.4, 7.0, -COMP_SELA / 2, COMP_SELA / 2))
    # sobe reto ate o topo plano
    topo = meia.rotate((90, 0, 0)).project()          # sombra vista de cima (x, z)
    placa = topo.extrude(0.01).rotate((-90, 0, 0)).mirror((0, 0, 1))
    zs = (meia.bounding_box()[2], meia.bounding_box()[5])
    placa = gf.caixa(-LARG_SELA / 2, LARG_SELA / 2, Y_BASE - 0.01, Y_BASE, *zs)
    bloco = Manifold.batch_hull([meia, placa])
    bloco = bloco - furo_tubo()
    for x in (X_PAR, -X_PAR):                                   # M3 que fecham o tubo
        bloco = bloco - no_tubo(cil_y(1.3, -1, 7.0, x, 0))
    # parafuso M4 de giro: a cabeca entra de lado e a rosca sai para cima
    bloco = bloco - cil_y(2.2, Y_BASE - 5.0, Y_BASE + 1, 0, Z_GIRO)
    cabeca = gf.caixa(0, LARG_SELA, Y_BASE - 8.2, Y_BASE - 4.9, Z_GIRO - 3.65, Z_GIRO + 3.65)
    sextavado = Manifold.cylinder(3.3, 4.2, 4.2, 6).rotate((-90, 0, 0)).translate((0, Y_BASE - 8.2, Z_GIRO))
    return bloco - cabeca - sextavado          # montada reta; ver inclina()


def calco():
    """Metade de baixo: fecha o tubo com 2 parafusos M3 x 12."""
    base = gf.caixa(-LARG_SELA / 2, LARG_SELA / 2, -9.0, -0.4, -COMP_SELA / 2, COMP_SELA / 2)
    base = base - cil_z(D_TUBO / 2, D_TUBO / 2, -60, 60)
    for x in (X_PAR, -X_PAR):
        base = base - cil_y(1.7, -12, 0, x, 0) - cil_y(3.1, -12, -5.5, x, 0)
    return no_tubo(base)


# ---------------- aro frontal ----------------
Z0, Z1 = 11.5, 31.0                # a luva comeca depois do olhal do garfo
R_FORA = 37.0


def oitavo(r):
    return secao([(r * np.cos(a), r * np.sin(a)) for a in np.radians(np.arange(22.5, 360, 45))])


def aro_base(r=R_FORA):
    luva = em_z(oitavo(r), Z0 + 6, Z1 - 1.5) + Manifold.batch_hull([
        em_z(oitavo(r - 3.5), Z0, Z0 + 0.01), em_z(oitavo(r), Z0 + 6, Z0 + 6.01)])
    luva = luva + Manifold.batch_hull([em_z(oitavo(r), Z1 - 1.51, Z1 - 1.5),
                                       em_z(oitavo(r - 1.8), Z1 - 0.01, Z1)])
    luva = luva - cil_z(D_CORPO / 2 + 0.2, D_CORPO / 2 + 0.2, Z0 - 1, Z_ALUM[0] + 0.2)
    luva = luva - cil_z(D_ARO / 2 + 0.15, D_ARO / 2 + 0.15, Z_ALUM[0], Z_ALUM[1] + 0.1)
    luva = luva - cil_z(D_ARO / 2 + 0.15, 26.0, Z_ALUM[1] - 2.4, Z_ALUM[1] + 0.1)
    luva = luva - cil_z(26.0, 27.5, Z_ALUM[1], Z1 + 0.1)          # boca chanfrada
    # sextavados nos 4 cantos
    for a in (45, 135, 225, 315):
        x, y = 31.6 * np.cos(np.radians(a)), 31.6 * np.sin(np.radians(a))
        porca = cil_z(3.4, 3.1, Z1 - 0.01, Z1 + 2.2, 6) - cil_z(1.2, 1.2, Z1 + 1.0, Z1 + 3)
        luva = luva + porca.translate((x, y, 0))
    return luva


def setor_cima(r0, r1, z0, z1, a0, a1):
    pts = [(0.0, 0.0)] + [(80 * np.cos(a), 80 * np.sin(a)) for a in np.radians(np.linspace(a0, a1, 40))]
    anel = (oitavo(r1) - oitavo(r0)) ^ secao(pts)
    return em_z(anel, z0, z1)


def aro_aba():
    """Pala de rali: avanca por cima e afina para os lados."""
    aro = aro_base()
    pala = setor_cima(R_FORA - 3.2, R_FORA, Z1 - 0.5, Z1 + 18, 0, 180)
    corte = em_x([(Z1 + 2, 2.0), (Z1 + 18.5, 26.0), (Z1 + 30, 26.0), (Z1 + 30, -5), (Z1 + 2, -5)], -60, 60)
    return aro + (pala - corte)


def aro_grade():
    """Grade quebra pedra: duas barras em pe e uma atravessada, na frente da lente."""
    aro = aro_base()
    topo = Z_LENTE + 5.0
    suporte = em_z(oitavo(R_FORA - 1.8) - oitavo(R_FORA - 8.0), Z1 - 0.5, topo)
    janelas = gf.caixa(-60, 60, -12, 12, Z1 + 1, topo - 3) + gf.caixa(-9, 9, -60, 60, Z1 + 1, topo - 3)
    suporte = suporte - janelas
    barras = Manifold()
    for x in (-11.0, 11.0):
        barras = barras + gf.caixa(x - 1.5, x + 1.5, -33, 33, topo - 3, topo)
    barras = barras + gf.caixa(-33, 33, -1.5, 1.5, topo - 3, topo)
    barras = barras ^ em_z(oitavo(R_FORA - 1.8), Z1, topo)
    return aro + suporte + barras


def aro_halo():
    """Aro limpo com um rasgo em volta da lente, para pintar ou por fita refletiva."""
    aro = aro_base()
    canal = cil_z(30.2, 30.2, Z1 - 1.0, Z1 + 1) - cil_z(28.4, 28.4, Z1 - 2, Z1 + 2)
    return aro - canal


# ---------------- aro escolhido: olhar de raptor ----------------
def bloco(cs, z0, z1, ch=2.0):
    """Placa com a borda da frente chanfrada em degraus finos."""
    m = cs.extrude(z1 - z0 - ch).translate((0, 0, z0))
    for i in range(6):
        camada = cs.offset(-ch * (i + 1) / 6, JoinType.Miter).extrude(ch / 6 + 0.01)
        m = m + camada.translate((0, 0, z1 - ch + i * ch / 6 - 0.01))
    return m


def encaixe(m):
    """Abre o encaixe do farol e a passagem do facho."""
    m = m - cil_z(D_CORPO / 2 + 0.2, D_CORPO / 2 + 0.2, Z0 - 9, Z_ALUM[0] + 0.2)
    m = m - cil_z(D_ARO / 2 + 0.15, D_ARO / 2 + 0.15, Z_ALUM[0], Z_ALUM[1] - 2.3)
    m = m - cil_z(D_ARO / 2 + 0.15, 26.0, Z_ALUM[1] - 2.4, Z_ALUM[1] + 0.1)
    return m - cil_z(26.0, 27.5, Z_ALUM[1], Z1 + 0.1)


def faixa(p0, p1, larg):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    n = p1 - p0
    n = np.array([-n[1], n[0]]) / np.linalg.norm(n) * larg / 2
    return secao([p0 + n, p1 + n, p1, p0 - n])


def raio():
    """Raio unico, tirado do desenho a lapis do usuario."""
    return secao([(-31.0, 17.5), (-1.3, 27.3), (2.6, 28.3), (5.7, 33.6), (45.6, 47.6),
                  (39.3, 28.0), (20.7, 27.1), (15.7, 26.0), (11.7, 23.8), (5.9, 18.5), (3.2,
                  18.6)])


def aro_raptor():
    """Sobrancelha brava, ponta para fora e para cima (+x), guelras e queixo.
    Devolve (aro inteiro, relevo do raio para pintar de laranja)."""
    corpo = secao([(-35, -15), (-35, 12), (-24, 27), (10, 37), (54, 50), (39, 27), (52, 20),
                   (37, 11), (36, -17), (19, -35), (-17, -35)])
    m = encaixe(bloco(corpo, Z0, Z1, 3.0))
    sob = secao([(-37, 5), (-33, 17), (-22, 29), (10, 39), (56, 52), (40, 27), (31, 23)])
    pala = bloco(sob, Z1 - 1, Z1 + 17, 3.0)
    pala = pala - em_x([(Z1 + 6, -20), (Z1 + 18, 40), (Z1 + 30, 40), (Z1 + 30, -20)], -70, 70)
    m = m + (pala - cil_z(19, 19, 20, Z_LENTE + 1.5))
    for y in (8.0, -1.0, -10.0):
        m = m - faixa((27.5, y - 4), (40, y + 3), 3.2).extrude(8).translate((0, 0, Z1 - 3.5))
    queixo = secao([(-17, -35), (19, -35), (27, -27), (9, -30), (1, -42), (-7, -30), (-25, -27)])
    m = m + bloco(queixo, Z1 - 8, Z1 + 7, 2.0)
    riscos = raio() ^ sob.offset(-1.4, JoinType.Miter)
    relevo = riscos.extrude(40).translate((0, 0, Z1)) ^ (m.translate((0, 0, 0.9)) - m)
    inteiro = m + relevo
    inteiro = max(inteiro.decompose(), key=lambda p: p.volume())
    return inteiro, relevo


# ---------------- previa ----------------
PRETO, PECA = (0.09, 0.09, 0.10), (0.24, 0.26, 0.29)
ALUM, LENTE, INOX = (0.82, 0.84, 0.86), (0.35, 0.5, 0.68), (0.72, 0.74, 0.77)


def cena(aro, giro_farol=0.0):
    corpo, alum, lente = farol()
    def gira(m):
        return m.rotate((giro_farol, 0, 0))
    pecas = [(gira(corpo), PRETO, 0), (gira(alum), ALUM, 0.1), (gira(lente), LENTE, 0.2)]
    if aro is not None:
        pecas.append((gira(aro), PECA, 0))
    pecas += [(garfo(), PECA, 0), (inclina(bracadeira()), PECA, 0), (inclina(calco()), PECA, 0)]
    pecas.append((haste(D_TUBO / 2), (0.55, 0.57, 0.6), 0))
    pecas.append((inclina(cil_y(4.0, Y_BASE + ESP_LING, Y_BASE + ESP_LING + 3.2, 0, Z_GIRO, 6)), INOX, 0.15))
    for s in (1, -1):
        x0, x1 = sorted((s * (X_OUT - 3.0), s * (X_OUT + 0.6)))
        pecas.append((cil_x(3.8, x0, x1, seg=6), INOX, 0.15))
    return pecas


def folha(aros):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    fp = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 24)
    W, H = 900, 760
    img = Image.new('RGB', (3 * W, 2 * H + 130), (236, 234, 229))
    d = ImageDraw.Draw(img)
    d.text((40, 28), 'Mini baja: farol preso direto no tubo', fill=(29, 31, 35), font=f)
    d.text((40, 76), 'Garfo com regulagem de altura nos 2 furos M4 e braçadeira no tubo. O aro da frente tem 3 modelos.',
           fill=(60, 62, 66), font=fp)
    nomes = [('A. Pala de rali', aros['aba']), ('B. Grade quebra pedra', aros['grade']),
             ('C. Aro limpo com friso', aros['halo'])]
    for i, (nome, aro) in enumerate(nomes):
        im, _ = gf.renderiza(cena(aro), -32, 14, (W, H))
        img.paste(im, (i * W, 130))
        d.text((i * W + 40, 130 + H - 50), nome, fill=(29, 31, 35), font=f)
    vistas = [(gf.renderiza(cena(aros['aba']), -90, 0, (W, H))[0], 'De lado'),
              (gf.renderiza(cena(aros['aba']), 0, 0, (W, H))[0], 'De frente'),
              (gf.renderiza(cena(None), 148, 22, (W, H))[0], 'Garfo visto por trás, sem o aro')]
    for i, (im, nome) in enumerate(vistas):
        img.paste(im, (i * W, 130 + H))
        d.text((i * W + 40, 130 + 2 * H - 50), nome, fill=(29, 31, 35), font=fp)
    img.save(os.path.join(SAIDA, 'previa_farol.png'))


def folha_raptor(aro, relevo):
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    fp = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 24)
    LARANJA = (1.0, 0.42, 0.04)

    def um(giro_farol=0.0):
        return cena(aro, giro_farol) + [(relevo.translate((0, 0, 0.05)), LARANJA, 0.45)]

    par = [(p.translate((62, 0, 0)), c, e) for p, c, e in um()]
    par += [(p.mirror((1, 0, 0)).translate((-62, 0, 0)), c, e) for p, c, e in um()]
    W, H = 1800, 800
    img = Image.new('RGB', (W, 2 * H + 130), (236, 234, 229))
    d = ImageDraw.Draw(img)
    d.text((40, 28), 'Mini baja: farol olhar de raptor, preso direto no tubo', fill=(29, 31, 35), font=f)
    d.text((40, 76), 'Aro em preto com raio em relevo para pintar de laranja. Suporte a 45 graus para o lado de fora.',
           fill=(60, 62, 66), font=fp)
    img.paste(gf.renderiza(par, 0, 4, (W, H))[0], (0, 130))
    for i, (ang, incl, nome) in enumerate(((-34, 14, 'De perto'), (-90, 0, 'De lado'), (180, 8, 'Por trás'))):
        img.paste(gf.renderiza(um(), ang, incl, (W // 3, H))[0], (i * W // 3, 130 + H))
        d.text((i * W // 3 + 30, 130 + 2 * H - 45), nome, fill=(29, 31, 35), font=fp)
    img.save(os.path.join(SAIDA, 'previa_farol.png'))


if __name__ == '__main__':
    aros = {'aba': aro_aba(), 'grade': aro_grade(), 'halo': aro_halo()}
    corpo, alum, lente = farol()
    luz = corpo + alum + lente
    g, c, br = garfo(), inclina(calco()), inclina(bracadeira())
    for n, m in [('garfo', g), ('calco', c), ('bracadeira', br)] + [('aro_' + k, v) for k, v in aros.items()]:
        print(n, m.status().name, 'pedacos', len(m.decompose()), 'x farol', round((m ^ luz).volume(), 1),
              np.round(np.subtract(m.bounding_box()[3:], m.bounding_box()[:3]), 1))
    for ang in (-10, -5, 5, 10):
        for k, v in aros.items():
            col = (v.rotate((ang, 0, 0)) ^ (g + c)).volume()
            if col > 0.5:
                print('bate no garfo: aro', k, 'inclinado', ang, round(col, 1))
        col = (luz.rotate((ang, 0, 0)) ^ g).volume()
        print('farol inclinado', ang, 'x garfo', round(col, 1))
    aro, relevo = aro_raptor()
    print('aro raptor', aro.status().name, 'pedacos', len(aro.decompose()), 'x farol', round((aro ^ luz).volume(), 1))
    for ang in (-10, -5, 0, 5, 8):
        print('  inclinado', ang, 'x garfo', round((aro.rotate((ang, 0, 0)) ^ (g + c)).volume(), 1))
    for x in (X_OUT + 0.7, -(X_OUT + 0.7)):          # chave nos parafusos M4
        chave = cil_x(4.0, *sorted((x, x + np.sign(x) * 30)))
        print('  chave M4', round((chave ^ aro).volume(), 1))
    folha_raptor(aro, relevo)
    for nome, m in (('esquerdo', aro), ('direito', aro.mirror((1, 0, 0)))):
        m = m.translate((0, 0, -m.bounding_box()[2]))          # costas na mesa
        gf.salva_stl(m, f'farol_aro_raptor_{nome}.stl')
        print(f'farol_aro_raptor_{nome}.stl', np.round(np.subtract(m.bounding_box()[3:], m.bounding_box()[:3]), 1),
              round(m.volume() / 1000, 1), 'cm3')
    tubo = haste(D_TUBO / 2 - 0.05)
    porca = inclina(cil_y(4.05, Y_BASE + ESP_LING, Y_BASE + ESP_LING + 5.0, 0, Z_GIRO))
    print('tubo x pecas', round((tubo ^ (g + c + br)).volume(), 2), 'garfo x bracadeira', round((g ^ br).volume(), 2),
          'calco x bracadeira', round((c ^ br).volume(), 2))
    for ang in (-10, -5, 0, 5):
        print('inclinado', ang, 'farol x porca', round((luz.rotate((ang, 0, 0)) ^ porca).volume(), 1),
              'farol x bracadeira', round((luz.rotate((ang, 0, 0)) ^ (br + c)).volume(), 1))
    print('porca x garfo', round((porca ^ g).volume(), 1), 'garfo x calco', round((g ^ c).volume(), 1),
          'farol x haste', round((luz ^ tubo).volume(), 1), 'aro x haste', round((aro ^ (tubo + br + c)).volume(), 1))
    fundo = Y_PONTE - 7
    for nome, m in (('garfo_esquerdo', g.translate((0, -fundo, 0)).rotate((90, 0, 0))),
                    ('garfo_direito', g.mirror((1, 0, 0)).translate((0, -fundo, 0)).rotate((90, 0, 0))),
                    ('bracadeira_cima', bracadeira().translate((0, -Y_BASE, 0)).rotate((-90, 0, 0))),
                    ('bracadeira_baixo', calco().translate((0, -Y_TUBO, -Z_GIRO)).rotate((-ANG_HASTE, 0, 0)).rotate((90, 0, 0)))):
        m = m.translate((0, 0, -m.bounding_box()[2]))
        gf.salva_stl(m, f'farol_{nome}.stl')
        print(f'farol_{nome}.stl', np.round(np.subtract(m.bounding_box()[3:], m.bounding_box()[:3]), 1),
              len(m.decompose()))
    print('ok')
