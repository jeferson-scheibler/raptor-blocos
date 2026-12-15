"""Case das barras de LED WS2812 da frente (STL, em mm).

Uso: python3 gera_fita.py   (precisa de manifold3d, numpy e Pillow)

Barra do usuario: 57,2 x 10,5 mm, 2,6 mm de espessura com os LEDs.
Eixos da peca montada: x ao longo da barra (+x aponta para fora do carro),
y para cima, z da traseira (0) para a frente.

Tres pecas por lado: carcaca (azul), lente (PLA transparente) e mascara (azul).
A mascara tem cara de farol auxiliar de jipe: caixa oitavada, aro em volta da
luz e grade de 3 barras. Dois parafusos M2 x 10 prendem mascara e lente na carcaca. Na ponta de
dentro, uma bracadeira com mais 2 M2 x 10 aperta o tubo de 6,5 mm do chassi (o tubo fica em
pe, deitado para tras ANGULO_TUBO graus com o chao). Saem pecas para os dois lados (espelhadas).
"""
import os
import struct

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold

SAIDA = os.path.dirname(os.path.abspath(__file__))

# ---------------- barra de LED ----------------
BARRA = (57.2, 10.5, 2.6)
FOLGA = 0.3
BOLSO = (BARRA[0] + 2 * FOLGA, BARRA[1] + 2 * FOLGA)

# ---------------- camadas, de tras para a frente ----------------
TUBO_D = 6.5                       # tubo do chassi, medido pelo usuario
R_CANAL = TUBO_D / 2 + 0.05         # furo da bracadeira, justo
PAREDE_C = 2.4                      # parede do anel
R_C = R_CANAL + PAREDE_C            # raio de fora do anel
ANGULO_TUBO = 60.0                  # tubo deitado para tras: angulo com o chao, visto de lado
X_C = -44.0 - R_CANAL - 0.9         # centro do tubo (afastado em faz_presilha se precisar)
Z_C = 10.0                          # tubo a frente das costas: cabe o labio de tras inteiro
BOCA_C = 6.0                        # fenda: o tubo entra com leve pressao e os parafusos fecham
ALTURA_C = 22.0                     # comprimento da bracadeira ao longo do tubo
PAREDE_RAIZ = 3.0                   # parede de plastico entre o tubo e a carcaca (era 0,8: quebrava ali)
MEIA_ORELHA = 6.2                   # meia espessura nas orelhas (2 x 6,2 = 12,4)
X_ORELHA = -11.0                    # ponta das orelhas, a partir do centro do tubo
SOBE_TAMPA = 0.5                    # folga entre carcaca e tampa: os parafusos apertam o tubo
PAR_TUBO = (-6.6, 5.0)              # parafusos da bracadeira: x e +-y, no eixo do tubo
CABECA_TUBO = 2.4                   # cabeca embutida: com M2 x 10 a ponta nao sobra atras
Z_BARRA = 7.6                      # fundo do bolso: costas da barra
Z_PRATELEIRA = Z_BARRA + BARRA[2] + 0.6   # onde a lente apoia (0,6 para os prismas)
ESP_LENTE = 1.55
Z_FRENTE = Z_PRATELEIRA + ESP_LENTE + 0.05   # frente da carcaca: a mascara apoia aqui
MASC_ESP, CHANFRO = 3.2, 1.6       # mascara: placa e chanfro da borda
ALT_ARO = 2.8                       # aro e grade saltados na frente
MOLDURA = 1.8                      # borda em volta da lente
FOLGA_LENTE = 0.2

SOLDA_X0 = 22.0                    # rebaixo para as soldas nas duas pontas
FURO_FIO = (25.5, -5.3, 1.6)       # x, y, raio: saida dos fios pelas costas
CABO = (-28.6, -22.6, -5.8, 3.2)   # saida do cabo, do lado do tubo: x0, x1, y0, y1
PARAFUSOS = [(34.5, -1.8), (-34.5, -1.8)]    # M2 x 10: mascara e lente na carcaca
R_PILOTO, R_FURO_LENTE, R_CABECA = 0.85, 1.2, 2.2
R_RESSALTO = 2.2                  # coluna da carcaca em volta de cada parafuso
Z_PILOTO = 3.0

def oitavado(x, y0, y1, c):
    """Retangulo de -x a x com os cantos cortados em c."""
    return [(-x, y0 + c), (-x + c, y0), (x - c, y0), (x, y0 + c),
            (x, y1 - c), (x - c, y1), (-x + c, y1), (-x, y1 - c)]


BORDA = -44.0                                    # ponta de dentro, onde sai a bracadeira
CONTORNO_Y = (-13.5, 12.0)                       # raiz do leque, um pouco para dentro dos cantos
CONTORNO = oitavado(-BORDA, -15.0, 13.5, 7.0)    # silhueta vista de frente
LENTE_BASE = oitavado(37.0, -8.4, 4.8, 3.0)      # assento da lente
FENDA = oitavado(28.4, -5.8, 2.2, 2.0)           # janela da luz
ARO = oitavado(31.4, -8.6, 5.0, 3.6)             # aro grosso em volta da janela
BARRAS = (-14.3, 0.0, 14.3)                      # grade: entre cada par de LEDs
LARG_BARRA = 2.2
ABA = [(-34.0, 6.4), (34.0, 6.4), (30.0, 11.4), (-30.0, 11.4)]   # aba de protecao em cima
ALT_ABA = 4.2
PORCAS = [(x, y) for x in (-38.0, 38.0) for y in (7.0, -8.6)]    # sextavados de enfeite
# easter egg: pegadas de ave de rapina andando para fora, no rodape
PEGADAS = [(8.0, -11.9, 8.0), (17.0, -11.1, -8.0), (26.0, -11.9, 8.0)]   # x, y, giro
FUNDO_PEGADA = 0.8


def pegada():
    """Pegada de 6 x 5 mm: tres dedos para a frente com garra e um para tras."""
    forma = CrossSection.circle(1.0, 24)
    for ang, comp in ((0.0, 3.6), (40.0, 3.0), (-40.0, 3.0), (180.0, 2.3)):
        dedo = secao([(0.0, -0.55), (comp * 0.65, -0.42), (comp, 0.0), (comp * 0.65, 0.42), (0.0, 0.55)])
        forma = forma + dedo.rotate(ang)
    return forma


def secao(pts):
    """Secao 2D; acerta o sentido dos pontos (precisa ser anti-horario)."""
    pts = [tuple(map(float, p)) for p in pts]
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return CrossSection([pts if area > 0 else pts[::-1]])


def prisma(pts, z0, z1):
    return secao(pts).extrude(z1 - z0).translate((0, 0, z0))


def caixa(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cilindro(x, y, r, z0, z1):
    return Manifold.cylinder(z1 - z0, r, r, 48).translate((x, y, z0))


def ao_longo_x(pts_yz, x0=-60.0, x1=60.0):
    """Prisma ao longo de x a partir de um perfil (y, z)."""
    # girando 90 graus em y, o ponto (u, v, h) vai para (h, v, -u)
    s = secao([(-z, y) for y, z in pts_yz]).extrude(x1 - x0)
    return s.rotate((0, 90, 0)).translate((x0, 0, 0))


def lente_2d(folga):
    """Contorno da lente. Recortada nos parafusos: eles passam ao lado dela, por
    dentro de um ressalto da carcaca, e a mascara prende a lente pela borda."""
    forma = secao(LENTE_BASE).offset(-folga, JoinType.Miter)
    for x, y in PARAFUSOS:
        forma = forma - CrossSection.circle(R_RESSALTO + folga, 48).translate((x, y))
    # alem dos parafusos ficariam lascas finas: corta
    meio = abs(PARAFUSOS[0][0]) - R_RESSALTO - folga
    return forma ^ CrossSection.square((2 * meio, 40)).translate((-meio, -20))


def faz_carcaca():
    corpo = prisma(CONTORNO, 0, Z_FRENTE) + faz_presilha()
    cortes = []
    # rebaixo da lente e bolso da barra
    cortes.append(lente_2d(0.0).extrude(10).translate((0, 0, Z_PRATELEIRA)))
    cortes.append(caixa(-BOLSO[0] / 2, BOLSO[0] / 2, -BOLSO[1] / 2, BOLSO[1] / 2, Z_BARRA, Z_PRATELEIRA + 0.01))
    for s in (1, -1):
        # rebaixo das soldas e saida dos fios pelas costas, nas duas pontas
        x0, x1 = sorted((s * SOLDA_X0, s * (BOLSO[0] / 2)))
        cortes.append(caixa(x0, x1, -7.2, BOLSO[1] / 2, Z_BARRA - 2.0, Z_BARRA + 0.01))
        cortes.append(cilindro(s * FURO_FIO[0], FURO_FIO[1], FURO_FIO[2], -1, Z_BARRA))
    # abertura grande para o cabo, na ponta de dentro, perto do tubo
    cortes.append(caixa(*CABO, -1, Z_BARRA))
    for x, y in PARAFUSOS:
        cortes.append(cilindro(x, y, R_PILOTO, Z_PILOTO, 30))
    for c in cortes:
        corpo = corpo - c
    return corpo


def ao_longo_y(r, y0, y1, x, z, seg=64):
    # girando -90 graus em x, o eixo z do cilindro passa a apontar para +y
    return Manifold.cylinder(y1 - y0, r, r, seg).rotate((-90, 0, 0)).translate((x, y0, z))


def faz_presilha():
    """Bracadeira na ponta de dentro: o tubo entra de lado pela fenda e dois
    parafusos, um acima e outro abaixo, fecham as orelhas em volta dele."""
    return presilha_em(centro_presilha())[0]


def furos_parafusos(xc):
    """Rosca direto no plastico da carcaca (a tampa tem o passante)."""
    cortes = []
    x, dy = PAR_TUBO
    for y in (dy, -dy):
        rosca = cilindro(x, y, R_PILOTO, Z_C - 12, Z_C + SOBE_TAMPA + 0.01)
        cortes.append(deita(rosca).translate((xc, 0, 0)))
    return cortes


def faz_tampa(xc):
    """Tampa separada: so a tampa e os parafusos apertam o tubo, nada forca a carcaca.
    Montada, na posicao do chassi (girada, em volta do tubo)."""
    y0, y1 = -ALTURA_C / 2, ALTURA_C / 2
    t = caixa(X_ORELHA, BORDA - xc - 1.0, y0, y1, Z_C + SOBE_TAMPA, Z_C + MEIA_ORELHA)
    t = t - ao_longo_y(R_CANAL, -30, 30, 0, Z_C)
    x, dy = PAR_TUBO
    for y in (dy, -dy):
        t = t - cilindro(x, y, R_FURO_LENTE, Z_C, Z_C + 30) - cilindro(x, y, R_CABECA, Z_C + MEIA_ORELHA - CABECA_TUBO, Z_C + 30)
    return t


def tampa_montada(xc):
    return deita(faz_tampa(xc)).translate((xc, 0, 0))


def tampa_impressa(xc):
    """Face de fora na mesa, canaleta do tubo para cima: sem suporte."""
    t = faz_tampa(xc).rotate((180, 0, 0))
    return t.translate((0, 0, -t.bounding_box()[2]))


def presilha_em(xc):
    """Bracadeira com o tubo em xc, girada para o angulo do tubo.
    Devolve (bracadeira, furo do tubo) ja girados."""
    y0, y1 = -ALTURA_C / 2, ALTURA_C / 2
    encosto = BORDA - xc                       # onde comeca o corpo
    corpo = (caixa(X_ORELHA, encosto + 1.0, y0, y1, Z_C - MEIA_ORELHA, Z_C))      # so o lado de tras: a tampa fecha pela frente
    tras = caixa(X_ORELHA, encosto + 1.0, y0, y1, Z_C - MEIA_ORELHA, Z_C - BOCA_C / 2)
    # enche embaixo do labio de tras ate a mesa: imprime sem suporte
    g = deita(tras)
    bloco = deita(corpo) + Manifold.batch_hull([g, g.project().extrude(0.01)])
    bloco = bloco ^ caixa(-30, 30, -30, 30, 0, 40)
    # raiz alargada: a abraçadeira abre em leque ate a altura toda da carcaca
    raiz = caixa(encosto - 0.5, encosto + 1.0, CONTORNO_Y[0], CONTORNO_Y[1] , 0, Z_FRENTE - 0.5)
    pe = deita(corpo) ^ caixa(-4.0, encosto + 1.0, -30, 30, 0, 40)
    bloco = bloco + Manifold.batch_hull([raiz, pe])
    bloco = bloco.translate((xc, 0, 0))
    # espaco da tampa: o leque da raiz nao entra nele (0,3 de folga)
    zona = caixa(X_ORELHA - 1, encosto - 0.7, y0 - 0.3, y1 + 0.3, Z_C + SOBE_TAMPA - 0.01, Z_C + 30)
    bloco = bloco - deita(zona).translate((xc, 0, 0))
    # a frente da carcaca, daqui para dentro, e da mascara
    bloco = bloco - caixa(BORDA - 0.2, 60, -40, 40, Z_FRENTE, 60)
    furo = ao_longo_y(R_CANAL, -30, 30, 0, Z_C)
    furo_g = deita(furo).translate((xc, 0, 0))
    bloco = bloco - furo_g
    for c in furos_parafusos(xc):
        bloco = bloco - c
    return bloco, furo_g


def deita(m):
    """Deita para tras (subindo, vai para -z) em volta do centro do tubo."""
    return m.translate((0, 0, -Z_C)).rotate((-(90.0 - ANGULO_TUBO), 0, 0)).translate((0, 0, Z_C))


def centro_presilha():
    """Afasta o tubo da ponta ate o furo nao comer o corpo (0,8 mm de sobra)."""
    corpo = prisma(secao(CONTORNO).offset(PAREDE_RAIZ, JoinType.Miter).to_polygons()[0], 0, Z_FRENTE)
    xc = X_C
    while (presilha_em(xc)[1] ^ corpo).volume() > 1e-3:
        xc -= 0.25
    return xc


def ao_longo_y_perfil(pts_xz, y0=-30.0, y1=30.0):
    """Prisma ao longo de y a partir de um perfil (x, z)."""
    # girando -90 graus em x, o ponto (u, v, h) vai para (u, h, -v)
    s = secao([(x, -z) for x, z in pts_xz]).extrude(y1 - y0)
    return s.rotate((-90, 0, 0)).translate((0, y0, 0))


def chanfrado(pts, z0, esp, chanfro):
    """Placa com a borda da frente chanfrada (contorno convexo)."""
    base = secao(pts)
    topo = base.offset(-chanfro, JoinType.Miter)
    a = base.extrude(esp - chanfro).translate((0, 0, z0))
    b = base.extrude(0.01).translate((0, 0, z0 + esp - chanfro - 0.01))
    c = topo.extrude(0.01).translate((0, 0, z0 + esp - 0.01))
    return a + Manifold.batch_hull([b, c])


def faz_mascara():
    """Mascara preta e robusta: aro grosso, grade, aba, sextavados e pegadas."""
    z1 = Z_FRENTE + MASC_ESP
    masc = chanfrado(CONTORNO, Z_FRENTE, MASC_ESP, CHANFRO)
    masc = masc + chanfrado(ARO, z1 - 0.01, ALT_ARO, 1.2)
    masc = masc + chanfrado(ABA, z1 - 0.01, ALT_ABA, 1.4)
    for x, y in PORCAS:
        masc = masc + Manifold.cylinder(1.8, 3.0, 2.7, 6).translate((x, y, z1 - 0.01))
        masc = masc - cilindro(x, y, 1.0, z1 + 0.8, 50)
    masc = masc - prisma(FENDA, 0, 50)
    for x in BARRAS:
        masc = masc + caixa(x - LARG_BARRA / 2, x + LARG_BARRA / 2, FENDA[1][1] - 0.5,
                            FENDA[5][1] + 0.5, Z_FRENTE, z1 + ALT_ARO)
    for x, y, giro in PEGADAS:
        marca = pegada().rotate(giro).translate((x, y))
        masc = masc - marca.extrude(10).translate((0, 0, z1 - FUNDO_PEGADA))
    for x, y in PARAFUSOS:
        masc = masc - cilindro(x, y, R_FURO_LENTE, 0, 50)
        masc = masc - cilindro(x, y, R_CABECA, Z_FRENTE + 0.8, 50)
    return masc


def para_imprimir(peca, virar=False):
    g = peca.rotate((0, 180, 0)) if virar else peca
    return g.translate((0, 0, -g.bounding_box()[2]))


def faz_lente():
    """Lente na posicao montada: prismas para dentro, sobre os LEDs."""
    placa = lente_2d(FOLGA_LENTE).extrude(ESP_LENTE).translate((0, 0, Z_PRATELEIRA))
    prismas = []
    x = -BARRA[0] / 2 + 0.5
    while x < BARRA[0] / 2 - 0.5:
        tri = secao([(x - 0.5, 0.0), (x + 0.5, 0.0), (x, -0.5)]).extrude(BARRA[1] - 0.4)
        # girando 90 graus em x, o ponto (u, v, h) vai para (u, -h, v)
        prismas.append(tri.rotate((90, 0, 0)).translate((0, BARRA[1] / 2 - 0.2, Z_PRATELEIRA)))
        x += 1.0
    lente = placa
    for p in prismas:
        lente = lente + p
    for px, py in PARAFUSOS:
        lente = lente - cilindro(px, py, R_FURO_LENTE, 0, 30)
    return lente


def barra_led():
    pcb = caixa(-BARRA[0] / 2, BARRA[0] / 2, -BARRA[1] / 2, BARRA[1] / 2, Z_BARRA, Z_BARRA + 1.6)
    leds = []
    for i in range(8):
        cx = -BARRA[0] / 2 + 3.6 + i * 7.15
        leds.append(caixa(cx - 2.5, cx + 2.5, -BARRA[1] / 2 + 0.6, -BARRA[1] / 2 + 5.6,
                          Z_BARRA + 1.6, Z_BARRA + BARRA[2]))
    return pcb, leds


def salva_stl(solido, nome):
    m = solido.to_mesh()
    v = np.asarray(m.vert_properties)[:, :3]
    f = np.asarray(m.tri_verts)
    with open(os.path.join(SAIDA, nome), 'wb') as arq:
        arq.write(b'mini baja fita'.ljust(80, b' '))
        arq.write(struct.pack('<I', len(f)))
        for tri in f:
            a, b, c = v[tri]
            n = np.cross(b - a, c - a)
            n = n / (np.linalg.norm(n) or 1)
            arq.write(struct.pack('<12fH', *n, *a, *b, *c, 0))


# ---------------- previa: rasterizador simples com z-buffer ----------------
def triangulos(solido):
    m = solido.to_mesh()
    v = np.asarray(m.vert_properties)[:, :3]
    return v[np.asarray(m.tri_verts)]


def renderiza(pecas, giro, incl, tam=(1100, 700), escala=None, fundo=(236, 234, 229)):
    """pecas: lista de (solido ou triangulos, cor rgb 0..1, brilho_proprio)."""
    W, H = tam[0] * 2, tam[1] * 2
    a, b = np.radians(giro), np.radians(incl)
    Rz = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    R = Rx @ Rz
    todos = []
    for s, cor, emis in pecas:
        t = s if isinstance(s, np.ndarray) else triangulos(s)
        todos.append((t @ R.T, np.array(cor), emis))
    pts = np.concatenate([t.reshape(-1, 3) for t, _, _ in todos])
    lo, hi = pts.min(0), pts.max(0)
    if escala is None:
        escala = 0.86 * min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1]))
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    zbuf = np.full((H, W), -1e9)
    img = np.zeros((H, W, 3))
    img[:] = np.array(fundo) / 255
    luz = np.array([-0.35, 0.55, 0.75]); luz /= np.linalg.norm(luz)
    luz2 = np.array([0.6, -0.2, 0.4]); luz2 /= np.linalg.norm(luz2)
    for t, cor, emis in todos:
        sx = (t[:, :, 0] - cx) * escala + W / 2
        sy = H / 2 - (t[:, :, 1] - cy) * escala
        sz = t[:, :, 2]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        k = 0.30 + 0.62 * np.clip(n @ luz, 0, 1) + 0.18 * np.clip(n @ luz2, 0, 1)
        for i in range(len(t)):
            x0, x1 = int(max(sx[i].min(), 0)), int(min(sx[i].max() + 1, W))
            y0, y1 = int(max(sy[i].min(), 0)), int(min(sy[i].max() + 1, H))
            if x0 >= x1 or y0 >= y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            (ax_, bx_, cx_), (ay_, by_, cy_) = sx[i], sy[i]
            d = (by_ - cy_) * (ax_ - cx_) + (cx_ - bx_) * (ay_ - cy_)
            if abs(d) < 1e-9:
                continue
            l1 = ((by_ - cy_) * (gx - cx_) + (cx_ - bx_) * (gy - cy_)) / d
            l2 = ((cy_ - ay_) * (gx - cx_) + (ax_ - cx_) * (gy - cy_)) / d
            l3 = 1 - l1 - l2
            dentro = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
            z = l1 * sz[i, 0] + l2 * sz[i, 1] + l3 * sz[i, 2]
            zb = zbuf[y0:y1, x0:x1]
            ok = dentro & (z > zb)
            if not ok.any():
                continue
            zb[ok] = z[ok]
            c = np.clip(cor * (emis + (1 - emis) * k[i]), 0, 1)
            img[y0:y1, x0:x1][ok] = c
    from PIL import Image
    im = Image.fromarray((img * 255).astype(np.uint8)).resize(tam, Image.LANCZOS)
    return im, escala


def parafusos_montados(xc):
    x, dy = PAR_TUBO
    z = Z_C + MEIA_ORELHA - CABECA_TUBO
    return [deita(cilindro(x, y, 1.9, z, z + 1.6) + cilindro(x, y, 1.0, z - 10, z)).translate((xc, 0, 0))
            for y in (dy, -dy)]


def previa(d, e):
    """d e e: dicionarios com carcaca, lente e mascara de cada lado."""
    from PIL import Image, ImageDraw, ImageFont
    AZUL, LENTE, ACESA = (0.17, 0.18, 0.20), (0.93, 0.95, 0.97), (1.0, 0.62, 0.12)
    PCB, LED, TUBO = (0.1, 0.3, 0.2), (0.96, 0.95, 0.9), (0.55, 0.57, 0.6)
    pcb, leds = barra_led()
    try:
        fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
        fonte_p = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except OSError:
        fonte = fonte_p = ImageFont.load_default()

    def montada(lado, dx=0.0, acesa=True):
        return [(lado['carcaca'].translate((dx, 0, 0)), AZUL, 0),
                (lado['tampa'], (0.3, 0.32, 0.36), 0),
                (lado['lente'].translate((dx, 0, 0)), ACESA if acesa else LENTE, 0.55 if acesa else 0.15),
                (lado['mascara'].translate((dx, 0, 0)), AZUL, 0)]

    W, H = 1000, 620
    vistas = []
    im, _ = renderiza(montada(d), -30, -16, (W, H))
    vistas.append((im, 'Montada, com o pisca aceso'))
    im, _ = renderiza(montada(d), 0, 0, (W, H))
    vistas.append((im, 'De frente (peça do lado direito)'))
    im, _ = renderiza([(d['carcaca'], AZUL, 0)], 180 + 25, -24, (W, H))
    vistas.append((im, 'Costas: saída do cabo do lado da braçadeira'))
    sobe = 13.0
    pecas = [(d['carcaca'], AZUL, 0), (pcb.translate((0, 0, sobe)), PCB, 0)]
    pecas += [(l.translate((0, 0, sobe)), LED, 0.2) for l in leds]
    pecas.append((d['lente'].translate((0, 0, 2.2 * sobe)), LENTE, 0.15))
    pecas.append((d['mascara'].translate((0, 0, 3.4 * sobe)), AZUL, 0))
    im, _ = renderiza(pecas, -30, -26, (W, H))
    vistas.append((im, 'Explodida: carcaça, barra, lente e máscara'))
    tubo = deita(ao_longo_y(TUBO_D / 2, -45, 45, 0, Z_C, 48)).translate((centro_presilha(), 0, 0))
    par = [(tubo, TUBO, 0)] + montada(d)
    par += [(p, (0.78, 0.79, 0.8), 0.1) for p in parafusos_montados(centro_presilha())]
    im, _ = renderiza(par, 38, -12, (W, H))
    vistas.append((im, 'No tubo, apertado por 2 parafusos M2 x 10'))
    mesa = [(para_imprimir(d['carcaca']).translate((0, 12, 0)), AZUL, 0),
            (para_imprimir(d['mascara']).translate((0, -22, 0)), AZUL, 0),
            (para_imprimir(d['lente'], True).translate((0, -48, 0)), LENTE, 0.15)]
    im, _ = renderiza(mesa, -20, -50, (W, H))
    vistas.append((im, 'Na mesa da impressora, sem suporte'))

    folha = Image.new('RGB', (3 * W, 2 * H + 120), (236, 234, 229))
    dr = ImageDraw.Draw(folha)
    dr.text((40, 30), 'Mini baja: farol de jipe robusto, com pegadas escondidas', fill=(29, 31, 35), font=fonte)
    dr.text((40, 72), 'Carcaça e máscara em PLA preto, lente em PLA transparente. '
            'Barra de 57,2 x 10,5 x 2,6 mm. Braçadeira de 2 parafusos para o tubo de 6,5 mm na ponta de dentro.',
            fill=(60, 62, 66), font=fonte_p)
    for i, (im, txt) in enumerate(vistas):
        x, y = (i % 3) * W, 120 + (i // 3) * H
        folha.paste(im, (x, y))
        dr.text((x + 40, y + H - 44), txt, fill=(29, 31, 35), font=fonte_p)
    folha.save(os.path.join(SAIDA, 'previa_fita.png'))


if __name__ == '__main__':
    d = {'carcaca': faz_carcaca(), 'lente': faz_lente(), 'mascara': faz_mascara()}
    e = {k: v.mirror((1, 0, 0)) for k, v in d.items()}
    for lado, pecas in (('direita', d), ('esquerda', e)):
        for k, v in pecas.items():
            s = para_imprimir(v, virar=(k == 'lente'))
            nome = f'fita_{k}_{lado}.stl'
            assert s.status().name == 'NoError', nome
            salva_stl(s, nome)
            bb = s.bounding_box()
            print(f'{nome}: {bb[3] - bb[0]:.1f} x {bb[4] - bb[1]:.1f} x {bb[5] - bb[2]:.1f} mm, '
                  f'{s.volume() / 1000:.1f} cm3')
    # a barra cabe? lente e mascara nao encostam na barra nem uma na outra
    pcb, leds = barra_led()
    barra = pcb
    for l in leds:
        barra = barra + l
    for k in ('carcaca', 'lente', 'mascara'):
        print('barra x', k, round((barra ^ d[k]).volume(), 3))
    print('lente x carcaca', round((d['lente'] ^ d['carcaca']).volume(), 3),
          'lente x mascara', round((d['lente'] ^ d['mascara']).volume(), 3),
          'mascara x carcaca', round((d['mascara'] ^ d['carcaca']).volume(), 3))
    xc = centro_presilha()
    t = tampa_impressa(xc)
    for lado, m in (('direita', t), ('esquerda', t.mirror((1, 0, 0)))):
        assert m.status().name == 'NoError'
        salva_stl(m, f'fita_tampa_{lado}.stl')
        bb = m.bounding_box()
        print(f'fita_tampa_{lado}.stl: {bb[3] - bb[0]:.1f} x {bb[4] - bb[1]:.1f} x {bb[5] - bb[2]:.1f} mm')
    tm = tampa_montada(xc)
    print('tampa x carcaca', round((tm ^ d['carcaca']).volume(), 3), 'tampa x mascara', round((tm ^ d['mascara']).volume(), 3),
          'tampa x lente', round((tm ^ d['lente']).volume(), 3))
    d['tampa'] = tm
    previa(d, e)
    print('ok')
