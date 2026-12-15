"""Case do mini baja (STL, em mm): base, tampa, gabarito, bandeja da ponte H,
presilhas e placa do botao de ligar.

Uso: python3 gera_case.py   (precisa de manifold3d, numpy e matplotlib)
Largura e comprimento das placas medidos pelo usuario, menos a ESP32 (tirada da
foto oficial da LILYGO, escala pelo passo de 2,54 mm). Furos da ESP32 (foto
oficial), do D4184 e do LM2596 HW-411 (fotos das placas do usuario) sao
APROXIMADOS: imprimir o gabarito antes. So a ponte H usa presilhas.
Alturas ainda sao ESTIMATIVAS.
O HW-039 e encaixado pelo dissipador, que fica para baixo, apoiado no piso.
"""
import os
import struct

import numpy as np
from manifold3d import Manifold

SAIDA = os.path.dirname(os.path.abspath(__file__))

# ------------- MEDIDAS DAS PLACAS: largura (x), comprimento (y) -------------
# dissipador do HW-039: 32,4 entre bornes e conector de sinal, 50,2 no outro sentido
HW = (32.4, 50.2)
ESP = (31.2, 39.0)       # TTGO T7 V1.3, so a placa (o USB passa ~1,6 da borda)
LM = (43.3, 21.2)        # LM2596 sem display
D4 = (34.0, 16.8)        # modulo D4184
TB = (20.5, 20.5)        # TB6612FNG: tamanho COMUM, ainda NAO medido
ESP_ESP, PCB = 1.6, 1.6

# furos de cada placa, a partir do canto inferior esquerdo (x, y)
FUROS_ESP = [(2.45, 36.6), (28.55, 3.9)]           # a borda do USB e y = 0
FUROS_D4 = [(2.0, 8.4 - 6.65), (2.0, 8.4 + 6.65)]  # na ponta do sinal (x = 0)

# LM2596 HW-411, visto por cima com a entrada em x = 0 (IN+ no lado de y maior).
# Comprimento: o usuario mediu 6 mm da ponta ate o centro do furo e a foto das
# costas indica 6,6; usado o meio termo. Lateral (2,4) tirada da foto.
LM_PONTA, LM_LADO = 6.4, 2.4
FUROS_LM = [(LM_PONTA, LM[1] - LM_LADO), (LM[0] - LM_PONTA, LM_LADO)]

# altura livre embaixo de cada placa
ALT_HW = 0.0             # o dissipador apoia direto no piso
BORDA_HW = 8.0           # altura da borda que segura o dissipador
ALT_ESP = 8.0            # conector de bateria no verso
ALT_LM = 5.0
ALT_D4 = 5.0
ALT_TB = 6.0

FOLGA = 0.4              # folga em volta de cada placa
PAREDE = 2.4
PISO = 2.4
INT_X, INT_Y, INT_Z = 175.0, 100.0, 52.0

PILOTO_M2, PILOTO_M25, PILOTO_M3 = 0.85, 1.05, 1.3     # raio do furo guia
R_COLUNA_M2, R_COLUNA_M25, R_COLUNA_M3 = 2.3, 2.5, 2.9
AFASTA_PRESILHA = 3.2    # da borda da placa ao centro do parafuso da presilha
R_PRESILHA, ESP_PRESILHA = 4.5, 2.0

# canto inferior esquerdo de cada placa, medido por dentro do case
PLACAS = {
    'HW-039':      (24.0, 40.0, HW, ALT_HW),
    'ESP32':       (78.0, 1.7, ESP, ALT_ESP),
    'LM2596':      (12.0, 8.0, LM, ALT_LM),
    'Farol 1':     (127.0, 5.0, D4, ALT_D4),
    'Farol 2':     (127.0, 29.0, D4, ALT_D4),
    'Pisca esq':   (127.0, 53.0, D4, ALT_D4),
    'Pisca dir':   (127.0, 77.0, D4, ALT_D4),
}

# bandeja da ponte H da direcao: peca separada, presa por 2 parafusos M3
BAND_X, BAND_Y, BAND_DX, BAND_DY, BAND_E = 80.0, 55.0, 40.0, 34.0, 2.4
BAND_ALT = 4.0           # colunas no piso que seguram a bandeja
BAND_FUROS = [(3.8, BAND_DY / 2), (BAND_DX - 3.8, BAND_DY / 2)]
TB_X, TB_Y = (BAND_DX - TB[0]) / 2, (BAND_DY - TB[1]) / 2

# janela do interruptor, na parede de tras
CH_X, CH_Z = 100.0, PISO + 34.0
CH_JAN_L, CH_JAN_A = 30.0, 28.0
CH_PARAF = 20.0          # parafusos M3 a +- isto do centro
CH_PLACA_L, CH_PLACA_A, CH_PLACA_E = 52.0, 34.0, 3.0
# corpo do botao medido pelo usuario: 19,5 x 12,4 (mais folga de impressao)
BOTAO_L, BOTAO_A = 12.4 + 0.3, 19.5 + 0.1
CH_APOIO = 1.5           # espessura onde o botao trava

# buzzer de encaixe: o usuario informou furo de 16 mm (mais folga de impressao)
BUZZER_D = 16.0 + 0.3
BUZZER_X, BUZZER_Z = 150.0, PISO + 35.0

# porta-fusiveis de painel: o usuario informou 12 mm (mais folga de impressao)
FUSIVEL_D = 12.0 + 0.3
FUSIVEL_X, FUSIVEL_Z = (137.0, 158.0), PISO + 36.0


def caixa(x, y, z, dx, dy, dz):
    return Manifold.cube((dx, dy, dz)).translate((x, y, z))


def cilindro(x, y, z, r, h):
    return Manifold.cylinder(h, r, r, 64).translate((x, y, z))


def berco(x, y, tam, alt, z0, aba=2.4, perna=6.0, sem_frente=False):
    """Apoio sob os quatro cantos e uma borda em L por fora de cada um.

    sem_frente tira a borda do lado y = 0 (onde o USB da ESP32 passa da placa).
    """
    w, d = tam
    t, ap = 1.6, 2.0     # espessura da borda, quanto o apoio entra sob a placa
    x0, y0, x1, y1 = x - FOLGA, y - FOLGA, x + w + FOLGA, y + d + FOLGA
    partes = []
    for cx, sx in ((x0, 1), (x1, -1)):
        for cy, sy in ((y0, 1), (y1, -1)):
            def bloco(ax, bx, ay, by, h):
                xs = sorted((cx + sx * ax, cx + sx * bx))
                ys = sorted((cy + sy * ay, cy + sy * by))
                return caixa(xs[0], ys[0], z0, xs[1] - xs[0], ys[1] - ys[0], h)
            frente = sem_frente and sy == 1
            if alt > 0:
                partes.append(bloco(0 if frente else -t, FOLGA + ap, 0 if frente else -t,
                                    FOLGA + ap, alt))                # apoio
            partes.append(bloco(-t, 0, 0 if frente else -t, perna, alt + aba))   # borda y
            if not frente:
                partes.append(bloco(-t, perna, -t, 0, alt + aba))                # borda x
    total = partes[0]
    for p in partes[1:]:
        total += p
    return total


# furos, raio da coluna e raio do furo guia de cada placa parafusada
def parafusos(nome):
    if nome == 'ESP32':
        return FUROS_ESP, R_COLUNA_M2, PILOTO_M2
    if nome == 'LM2596':
        return FUROS_LM, R_COLUNA_M25, PILOTO_M25
    return FUROS_D4, R_COLUNA_M2, PILOTO_M2


def com_colunas(solido, nome, x, y, alt, z0):
    """Colunas com furo guia sob os furos da placa."""
    furos, raio, piloto = parafusos(nome)
    for fx, fy in furos:
        solido += cilindro(x + fx, y + fy, z0, raio, alt)
    for fx, fy in furos:
        solido -= cilindro(x + fx, y + fy, z0 + alt - 6.0, piloto, 7.0)
    return solido


def centros_presilha(x, y, tam):
    """Dois pontos em diagonal, por fora dos lados y da placa."""
    w, d = tam
    recuo = min(14.0, w / 2)
    return [(x + recuo, y - AFASTA_PRESILHA), (x + w - recuo, y + d + AFASTA_PRESILHA)]


def com_presilhas(solido, x, y, tam, alt, z0):
    """Colunas ao lado da placa, na altura do topo dela, para parafuso M3 + presilha."""
    for cx, cy in centros_presilha(x, y, tam):
        solido += cilindro(cx, cy, z0, R_COLUNA_M3, alt + PCB)
    for cx, cy in centros_presilha(x, y, tam):
        fundo = max(z0 - 1.5, z0 + alt + PCB - 7.0)
        solido -= cilindro(cx, cy, fundo, PILOTO_M3, 9.0)
    return solido


def apoio_placa(nome, x, y, z0, alt):
    tam = PLACAS[nome][2]
    if nome == 'HW-039':
        return berco(x, y, tam, alt, z0, aba=BORDA_HW, perna=10.0)
    solido = berco(x, y, tam, alt, z0, sem_frente=(nome == 'ESP32'))
    return com_colunas(solido, nome, x, y, alt, z0)


CANTOS = [(3.5, 3.5), (INT_X - 3.5, 3.5), (3.5, INT_Y - 3.5), (INT_X - 3.5, INT_Y - 3.5)]


def faz_base():
    ex, ey = INT_X + 2 * PAREDE, INT_Y + 2 * PAREDE
    base = caixa(-PAREDE, -PAREDE, 0, ex, ey, PISO + INT_Z) - caixa(0, 0, PISO, INT_X, INT_Y, INT_Z + 1)

    # abas para prender no mini baja (parafuso M4)
    for lado in (-1, 1):
        for y in (22.0, INT_Y - 22.0):
            xi = -PAREDE - 11 if lado < 0 else INT_X + PAREDE - 0.5
            aba = caixa(xi, y - 7, 0, 11.5, 14, 4)
            furo = cilindro(-PAREDE - 5.5 if lado < 0 else INT_X + PAREDE + 5.5, y, -1, 2.25, 6)
            base += aba - furo

    dentro = caixa(0, 0, 0, INT_X, INT_Y, PISO + INT_Z)
    for nome, (x, y, tam, alt) in PLACAS.items():
        # o que passar das paredes e cortado; furos guia nao atravessam o fundo
        base += apoio_placa(nome, x, y, PISO, alt) ^ dentro
    for nome, (x, y, tam, alt) in PLACAS.items():
        if nome != 'HW-039':
            furos, _, piloto = parafusos(nome)
            for fx, fy in furos:
                base -= cilindro(x + fx, y + fy, PISO + alt - 5.0, piloto, 6.0)

    # colunas da bandeja da ponte H
    for fx, fy in BAND_FUROS:
        base += cilindro(BAND_X + fx, BAND_Y + fy, PISO, 3.6, BAND_ALT)
    for fx, fy in BAND_FUROS:
        base -= cilindro(BAND_X + fx, BAND_Y + fy, 1.0, PILOTO_M3, PISO + BAND_ALT)

    # colunas dos parafusos da tampa (M3 direto no plastico)
    for x, y in CANTOS:
        base += cilindro(x, y, PISO, 3.8, INT_Z)
    for x, y in CANTOS:
        base -= cilindro(x, y, PISO + INT_Z - 12, 1.3, 13)

    topo = PISO + INT_Z

    def rasgo_parede_x(x_parede, yc, largura, fundo):
        return caixa(x_parede - 1, yc - largura / 2, fundo, PAREDE + 2, largura, topo - fundo + 1)

    def rasgo_parede_y(y_parede, xc, largura, fundo):
        return caixa(xc - largura / 2, y_parede - 1, fundo, largura, PAREDE + 2, topo - fundo + 1)

    # esquerda: fios grossos (bateria e motor de tracao), perto dos bornes do HW-039
    for yc in (50.0, 80.0):
        base -= rasgo_parede_x(-PAREDE, yc, 11, PISO + 22)
    # direita: um rasgo para cada D4184 (2 farois e 2 piscas)
    for nome in ('Farol 1', 'Farol 2', 'Pisca esq', 'Pisca dir'):
        base -= rasgo_parede_x(INT_X, PLACAS[nome][1] + D4[1] / 2, 8, PISO + 8)
    # direita: furo para conector de antena externa (SMA de painel)
    antena = Manifold.cylinder(PAREDE + 2, 3.25, 3.25, 64).rotate((0, 90, 0))
    base -= antena.translate((INT_X - 1, 30.0, PISO + 38))

    # tras: motor da direcao + encoder
    base -= rasgo_parede_y(INT_Y, 67.0, 10, PISO + 22)
    # tras: furo redondo onde o buzzer encaixa
    furo = Manifold.cylinder(PAREDE + 2, BUZZER_D / 2, BUZZER_D / 2, 96).rotate((-90, 0, 0))
    base -= furo.translate((BUZZER_X, INT_Y - 1, BUZZER_Z))
    # frente: furos dos porta-fusiveis de painel
    furo = Manifold.cylinder(PAREDE + 2, FUSIVEL_D / 2, FUSIVEL_D / 2, 96).rotate((-90, 0, 0))
    for xf in FUSIVEL_X:
        base -= furo.translate((xf, -PAREDE - 1, FUSIVEL_Z))
    # frente: cabo do sensor de distancia
    base -= rasgo_parede_y(-PAREDE, 118.0, 8, PISO + 28)

    # tras: janela do interruptor e furos da placa que vai por fora
    base -= caixa(CH_X - CH_JAN_L / 2, INT_Y - 1, CH_Z - CH_JAN_A / 2, CH_JAN_L, PAREDE + 2, CH_JAN_A)
    deitado = Manifold.cylinder(PAREDE + 2, 1.7, 1.7, 48).rotate((-90, 0, 0))
    for lado in (-1, 1):
        base -= deitado.translate((CH_X + lado * CH_PARAF, INT_Y - 1, CH_Z))

    # frente: abertura do USB e da chave da ESP32
    ex0 = PLACAS['ESP32'][0]
    z_placa = PISO + ALT_ESP + ESP_ESP
    base -= caixa(ex0 + 3.5, -PAREDE - 1, z_placa - 3, 25.5, PAREDE + 1.01, 11)

    # ventilacao: tras e frente na area do HW-039/LM2596, e lateral esquerda
    for i in range(6):
        base -= caixa(20 + i * 7, INT_Y - 1, PISO + 6, 3, PAREDE + 2, 20)
    for i in range(6):
        base -= caixa(20 + i * 7, -PAREDE - 1, PISO + 14, 3, PAREDE + 2, 20)
    for i in range(3):
        base -= caixa(-PAREDE - 1, 58 + i * 6, PISO + 4, PAREDE + 2, 3, 20)
    return base


def faz_tampa():
    """Modelada ja na posicao de impressao: face de fora na mesa."""
    ex, ey = INT_X + 2 * PAREDE, INT_Y + 2 * PAREDE
    tampa = caixa(-PAREDE, -PAREDE, 0, ex, ey, 2.4)
    g = 0.3
    aba = caixa(g, g, 2.4, INT_X - 2 * g, INT_Y - 2 * g, 3) - \
        caixa(g + 1.6, g + 1.6, 2.3, INT_X - 2 * g - 3.2, INT_Y - 2 * g - 3.2, 4)
    # a tampa e virada em torno do eixo x: y vira INT_Y - y
    for x, y in CANTOS:
        aba -= cilindro(x, INT_Y - y, 2, 4.3, 4)
    tampa += aba
    for x, y in CANTOS:
        tampa -= cilindro(x, INT_Y - y, -1, 1.7, 8)
        tampa -= cilindro(x, INT_Y - y, -0.01, 3.1, 1.3)

    def rasgos(x0, n, passo, y0, comp):
        t = tampa
        for i in range(n):
            t -= caixa(x0 + i * passo, INT_Y - y0 - comp, -1, 3, comp, 5)
        return t

    tampa = rasgos(24, 6, 6, 44, 40)       # HW-039
    tampa = rasgos(18, 6, 6, 8, 20)        # LM2596
    tampa = rasgos(86, 5, 6.5, 60, 20)     # ponte H da direcao
    tampa = rasgos(133, 4, 6.5, 8, 84)     # os quatro D4184
    return tampa


def faz_bandeja():
    """Bandeja da ponte H: se o modulo tiver outro tamanho, so ela e reimpressa."""
    b = caixa(0, 0, 0, BAND_DX, BAND_DY, BAND_E)
    # berco sem a borda dos lados x, para nao disputar espaco com os parafusos
    b += com_presilhas(berco(TB_X, TB_Y, TB, ALT_TB, BAND_E, perna=5.0), TB_X, TB_Y, TB, ALT_TB, BAND_E)
    for fx, fy in BAND_FUROS:
        b -= cilindro(fx, fy, -1, 1.7, BAND_E + 2)
    return b


def faz_presilha():
    return cilindro(0, 0, 0, R_PRESILHA, ESP_PRESILHA) - cilindro(0, 0, -1, 1.7, ESP_PRESILHA + 2)


def faz_presilhas():
    """2 em uso (ponte H) e 2 de reserva."""
    total = None
    for i in range(4):
        p = faz_presilha().translate((12.0 * (i % 2), 12.0 * (i // 2), 0))
        total = p if total is None else total + p
    return total


def faz_placa_chave():
    """Placa que cobre a janela, por fora. z = 0 e a face de fora (vai na mesa).

    Botao de tecla com o lado comprido em pe. Em volta do furo a placa afina
    para CH_APOIO, para as travas de pressao do botao conseguirem prender.
    """
    def centrado(dx, dy, z, dz):
        return caixa(-dx / 2, -dy / 2, z, dx, dy, dz)

    p = centrado(CH_PLACA_L, CH_PLACA_A, 0, CH_PLACA_E)
    p -= centrado(18.0, 26.0, CH_APOIO, CH_PLACA_E)
    p -= centrado(BOTAO_L, BOTAO_A, -1, CH_PLACA_E + 2)
    for lado in (-1, 1):
        p -= cilindro(lado * CH_PARAF, 0, -1, 1.7, CH_PLACA_E + 2)
    return p


def faz_gabarito(pecas=(('ESP32', 0.0, 0.0), ('Farol 1', 45.0, 0.0), ('LM2596', 45.0, 32.0))):
    """Pecas baixas para conferir tamanho e FUROS antes de imprimir a base."""
    total = None
    for nome, px, py in pecas:
        w, d = PLACAS[nome][2]
        z0 = 1.2
        moldura = caixa(px - 2, py - 2, 0, w + 4, d + 4, z0) - caixa(px + 4, py + 4, -1, w - 8, d - 8, 4)
        p = moldura + apoio_placa(nome, px, py, z0, 3.0)
        # base sob cada coluna, para nenhuma ficar solta
        furos, raio, piloto = parafusos(nome)
        for fx, fy in furos:
            p += cilindro(px + fx, py + fy, 0, raio + 1.2, z0)
            p -= cilindro(px + fx, py + fy, -1, piloto, 10)
        total = p if total is None else total + p
    return total


def salva_stl(solido, nome):
    m = solido.to_mesh()
    v = np.asarray(m.vert_properties)[:, :3]
    f = np.asarray(m.tri_verts)
    with open(os.path.join(SAIDA, nome), 'wb') as arq:
        arq.write(b'mini baja'.ljust(80, b' '))
        arq.write(struct.pack('<I', len(f)))
        for tri in f:
            a, b, c = v[tri]
            n = np.cross(b - a, c - a)
            n = n / (np.linalg.norm(n) or 1)
            arq.write(struct.pack('<12fH', *n, *a, *b, *c, 0))


def previa(base, tampa, montagem):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig = plt.figure(figsize=(15, 6), facecolor='white')
    vistas = [(montagem, 'Base com a bandeja (inclinada)', 42, -62),
              (montagem, 'Vista de cima', 90, -90),
              (tampa, 'Tampa (como vai na mesa, virada)', 55, -62)]
    for i, (s, titulo, elev, azim) in enumerate(vistas):
        m = s.refine_to_length(6).to_mesh()
        v = np.asarray(m.vert_properties)[:, :3]
        tris = v[np.asarray(m.tri_verts)]
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        luz = np.array([0.3, -0.5, 0.8])
        k = 0.45 + 0.55 * np.clip(n @ (luz / np.linalg.norm(luz)), 0, 1)
        cores = np.clip(np.outer(k, [0.95, 0.42, 0.11]), 0, 1)
        ax = fig.add_subplot(1, 3, i + 1, projection='3d')
        ax.add_collection3d(Poly3DCollection(tris, facecolors=cores, edgecolors=cores, linewidths=0.2))
        lo, hi = v.min(0), v.max(0)
        ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
        ax.set_box_aspect(hi - lo)
        ax.set_proj_type('ortho')
        ax.view_init(elev, azim)
        ax.set_axis_off()
        ax.set_title(titulo)
        if i == 1:
            for nome, (x, y, (w, d), alt) in PLACAS.items():
                ax.text(x + w / 2, y + d / 2, PISO + INT_Z + 5, nome, ha='center', va='center',
                        fontsize=8, zorder=100)
            ax.text(BAND_X + BAND_DX / 2, BAND_Y + BAND_DY / 2, PISO + INT_Z + 5, 'Ponte H\ndireção',
                    ha='center', va='center', fontsize=8, zorder=100)
            ax.text(CH_X, INT_Y + 8, PISO + INT_Z + 5, 'interruptor', ha='center', fontsize=8, zorder=100)
    fig.tight_layout()
    fig.savefig(os.path.join(SAIDA, 'previa.png'), dpi=110)


def planta(montagem):
    """Vista de cima: cada tom mais claro e um corte mais alto da peca."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch, Rectangle
    from matplotlib.path import Path

    fig, ax = plt.subplots(figsize=(14, 8.4), facecolor='white')
    cortes = [(1.5, '#1b1d20'), (PISO + 1.0, '#a8480f'), (PISO + 5.9, '#d65c14'),
              (PISO + 9.0, '#f26b1d'), (PISO + 21.0, '#f9a066')]
    ax.add_patch(Rectangle((0, 0), INT_X, INT_Y, color='#eef0f2', zorder=0))
    for ordem, (z, cor) in enumerate(cortes[1:], 1):
        verts, codigos = [], []
        for poli in montagem.slice(z).to_polygons():
            p = list(poli) + [poli[0]]
            verts += p
            codigos += [Path.MOVETO] + [Path.LINETO] * (len(p) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codigos), facecolor=cor, edgecolor='none', zorder=ordem))
    for nome, (x, y, (w, d), alt) in PLACAS.items():
        ax.add_patch(Rectangle((x, y), w, d, fill=False, ls='--', lw=0.9, ec='#2b2e34', zorder=9))
        ax.text(x + w / 2, y + d / 2, nome, ha='center', va='center', fontsize=11, zorder=10)
    x, y, (w, d), _ = PLACAS['LM2596']
    for t, dx in (('IN', 4.5), ('OUT', w - 5.0)):
        ax.text(x + dx, y + d / 2, t, ha='center', va='center', fontsize=9, zorder=10)
    ax.add_patch(Rectangle((BAND_X + TB_X, BAND_Y + TB_Y), *TB, fill=False, ls='--', lw=0.9, zorder=9))
    ax.text(BAND_X + BAND_DX / 2, BAND_Y + BAND_DY / 2, 'Ponte H\ndireção', ha='center', va='center',
            fontsize=10, zorder=10)
    notas = [(CH_X, INT_Y + 7, 'interruptor'), (67, INT_Y + 7, 'motor da direção\ne encoder'),
             (BUZZER_X, INT_Y + 7, 'buzzer'), (118, -8, 'sensor'), (FUSIVEL_X[0], -8, 'fusível'), (FUSIVEL_X[1], -8, 'fusível'), (93.5, -8, 'USB da ESP32'),
             (-14, 65, 'bateria e\nmotor de\ntração'), (INT_X + 15, 50, 'faróis e\npiscas'),
             (INT_X + 12, 30, '')]
    for x, y, t in notas:
        ax.text(x, y, t, ha='center', va='center', fontsize=10)
    ax.set_xlim(-28, INT_X + 28)
    ax.set_ylim(-14, INT_Y + 14)
    ax.set_aspect('equal')
    ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(os.path.join(SAIDA, 'planta.png'), dpi=120)


if __name__ == '__main__':
    base, tampa, gab = faz_base(), faz_tampa(), faz_gabarito()
    bandeja, presilhas = faz_bandeja(), faz_presilhas()

    def confere(rotulo, a, b):
        v = (a ^ b).volume()
        print(f'{rotulo:34s} interferencia: {v:.2f} mm3')
        assert v < 0.01, rotulo

    # as placas (so o circuito impresso) nao podem bater no plastico
    for nome, (x, y, (w, d), alt) in PLACAS.items():
        confere(nome, caixa(x, y, PISO + alt + 0.01, w, d, PCB), base)
    x, y, _, alt = PLACAS['ESP32']
    z = PISO + alt + ESP_ESP + 0.01
    confere('USB da ESP32', caixa(x + 18, y - 1.65, z, 8, 5.5, 3), base)
    confere('chave da ESP32', caixa(x + 6.3, y - 1.2, z, 8.5, 4, 3), base)
    nomes = list(PLACAS)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            ax, ay, (aw, ad), _ = PLACAS[a]
            bx, by, (bw, bd), _ = PLACAS[b]
            assert ax + aw <= bx or bx + bw <= ax or ay + ad <= by or by + bd <= ay, (a, b)

    # cabeca dos parafusos nao pode bater nas bordas
    for nome, (x, y, _, alt) in PLACAS.items():
        if nome != 'HW-039':
            for fx, fy in parafusos(nome)[0]:
                confere('parafuso ' + nome, cilindro(x + fx, y + fy, PISO + alt + PCB + 0.01, 2.35 if nome == 'LM2596' else 2.0, 2.0), base)

    # bandeja montada, placa da ponte H e presilhas dela
    z_band = PISO + BAND_ALT + 0.01
    montada = bandeja.translate((BAND_X, BAND_Y, z_band))
    confere('bandeja x base', montada, base)
    confere('TB6612 x bandeja', caixa(TB_X, TB_Y, BAND_E + ALT_TB + 0.01, TB[0], TB[1], PCB), bandeja)
    for cx, cy in centros_presilha(TB_X, TB_Y, TB):
        pr = faz_presilha().translate((cx, cy, BAND_E + ALT_TB + PCB + 0.01))
        confere('presilha da ponte H x bandeja', pr, bandeja)
        confere('presilha da ponte H x base', pr.translate((BAND_X, BAND_Y, z_band)), base)
    for fx, fy in BAND_FUROS:      # cabeca do parafuso da bandeja livre
        confere('parafuso da bandeja', cilindro(fx, fy, BAND_E + 0.01, 3.0, 3.0), bandeja)

    placa = faz_placa_chave().rotate((90, 0, 0)).translate((CH_X, INT_Y + PAREDE + CH_PLACA_E + 0.01, CH_Z))
    confere('placa do botao x base', placa, base)
    assert CH_PLACA_A / 2 + CH_Z <= PISO + INT_Z, 'placa passa do topo'

    # tampa no lugar (virada) nao pode bater na base
    fechada = tampa.rotate((180, 0, 0)).translate((0, INT_Y, PISO + INT_Z + 2.4))
    confere('tampa x base', fechada, base)

    pecas = [(faz_gabarito((('LM2596', 0.0, 0.0),)), 'gabarito_lm2596.stl', 1),
             (base, 'base.stl', 1), (tampa, 'tampa.stl', 1), (gab, 'gabarito.stl', 3),
             (bandeja, 'bandeja_ponte_h.stl', 1), (presilhas, 'presilhas.stl', 4),
             (faz_placa_chave(), 'placa_botao.stl', 1)]
    for s, nome, esperado in pecas:
        bb = s.bounding_box()
        tam = [bb[i + 3] - bb[i] for i in range(3)]
        print(nome, 'tamanho', [round(t, 1) for t in tam], 'pecas:', len(s.decompose()), s.status(),
              'volume cm3:', round(s.volume() / 1000, 1))
        assert max(tam) <= 256, 'nao cabe na A1'
        assert len(s.decompose()) == esperado, (nome, 'parte solta')
        salva_stl(s, nome)
    previa(base, tampa, base + montada)
    planta(base + montada)
