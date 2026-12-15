"""Case do mini baja: base, tampa e gabarito de encaixe (STL, em mm).

Uso: python3 gera_case.py   (precisa de manifold3d, numpy e matplotlib)
Largura e comprimento medidos pelo usuario. Alturas ainda sao ESTIMATIVAS.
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
ESP = (31.2, 40.5)       # TTGO T7 V1.3
LM = (43.3, 21.2)        # LM2596 sem display
D4 = (34.0, 16.8)        # modulo D4184
ESP_ESP, PCB = 1.6, 1.6

# altura livre embaixo de cada placa
ALT_HW = 0.0             # o dissipador apoia direto no piso
BORDA_HW = 8.0           # altura da borda que segura o dissipador
ALT_ESP = 8.0            # conector de bateria no verso
ALT_LM = 5.0
ALT_D4 = 5.0

FOLGA = 0.4              # folga em volta de cada placa
PAREDE = 2.4
PISO = 2.4
INT_X, INT_Y, INT_Z = 140.0, 100.0, 52.0

# canto inferior esquerdo de cada placa, medido por dentro do case
PLACAS = {
    'HW-039':       (28.8, 33.9, HW, ALT_HW),
    'ESP32':        (80.0, 1.8, ESP, ALT_ESP),
    'LM2596':       (20.0, 4.0, LM, ALT_LM),
    'D4184 esq':    (90.0, 50.0, D4, ALT_D4),
    'D4184 dir':    (90.0, 76.0, D4, ALT_D4),
}


def caixa(x, y, z, dx, dy, dz):
    return Manifold.cube((dx, dy, dz)).translate((x, y, z))


def cilindro(x, y, z, r, h):
    return Manifold.cylinder(h, r, r, 64).translate((x, y, z))


def berco(x, y, tam, alt, z0, aba=2.4, perna=6.0):
    """Apoio sob os quatro cantos e uma borda em L por fora de cada um."""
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
            partes.append(bloco(-t, FOLGA + ap, -t, FOLGA + ap, alt))   # apoio
            partes.append(bloco(-t, 0, -t, perna, alt + aba))           # borda y
            partes.append(bloco(-t, perna, -t, 0, alt + aba))           # borda x
    total = partes[0]
    for p in partes[1:]:
        total += p
    return total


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

    for x, y, tam, alt in PLACAS.values():
        # o que passar das paredes e cortado
        extra = {'aba': BORDA_HW, 'perna': 10.0} if tam == HW else {}
        base += berco(x, y, tam, alt, PISO, **extra) ^ caixa(0, 0, 0, INT_X, INT_Y, PISO + INT_Z)

    # colunas dos parafusos da tampa (M3 direto no plastico)
    for x, y in CANTOS:
        base += cilindro(x, y, PISO, 3.8, INT_Z)
    for x, y in CANTOS:
        base -= cilindro(x, y, PISO + INT_Z - 12, 1.3, 13)

    topo = PISO + INT_Z

    def rasgo_parede_x(x_parede, yc, largura, fundo):
        return caixa(x_parede - 1, yc - largura / 2, fundo, PAREDE + 2, largura, topo - fundo + 1)

    # esquerda: fios grossos (bateria e motor), perto dos bornes do HW-039
    for yc in (45.0, 73.0):
        base -= rasgo_parede_x(-PAREDE, yc, 11, PISO + 22)
    # direita: fios das duas fitas de LED
    for yc in (58.5, 84.5):
        base -= rasgo_parede_x(INT_X, yc, 8, PISO + 8)
    # direita: furo para conector de antena externa (SMA de painel)
    antena = Manifold.cylinder(PAREDE + 2, 3.25, 3.25, 64).rotate((0, 90, 0))
    base -= antena.translate((INT_X - 1, 30.0, PISO + 38))

    # frente: abertura do USB e da chave da ESP32
    ex0 = PLACAS['ESP32'][0]
    z_placa = PISO + ALT_ESP + ESP_ESP
    base -= caixa(ex0 + 3.5, -PAREDE - 1, z_placa - 3, 25.5, PAREDE + 1.01, 11)

    # ventilacao: fundo (atras) e frente, na altura do dissipador
    for i in range(12):
        base -= caixa(18 + i * 7, INT_Y - 1, PISO + 6, 3, PAREDE + 2, 20)
    for i in range(6):
        base -= caixa(24 + i * 7, -PAREDE - 1, PISO + 12, 3, PAREDE + 2, 20)
    for i in range(6):
        base -= caixa(-PAREDE - 1, 40 + i * 7, PISO + 4, PAREDE + 2, 3, 20)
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
    # ventilacao sobre o HW-039 e o LM2596
    for i in range(8):
        tampa -= caixa(24 + i * 6, INT_Y - 80, -1, 3, 38, 5)
    for i in range(6):
        tampa -= caixa(24 + i * 6.5, INT_Y - 23, -1, 3, 16, 5)
    return tampa


def faz_gabarito():
    """Pecas baixas, so para conferir largura e comprimento de cada placa."""
    pecas, x = [], 0.0
    posicoes = [(HW, 0, 0), (ESP, 62, 0), (LM, 0, 62), (D4, 62, 47), (D4, 62, 75)]
    total = None
    for tam, px, py in posicoes:
        w, d = tam
        moldura = caixa(px - 2, py - 2, 0, w + 4, d + 4, 1.2) - caixa(px + 4, py + 4, -1, w - 8, d - 8, 4)
        extra = {'aba': 4.0, 'perna': 10.0} if tam == HW else {}
        alt = 0.0 if tam == HW else 2.0
        if tam == HW:
            moldura = caixa(px - 2, py - 2, 0, w + 4, d + 4, 1.2) - caixa(px + 4, py + 4, -1, w - 8, d - 8, 4)
        p = moldura + berco(px, py, tam, alt, 0.0, **extra)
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


def previa(base, tampa):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig = plt.figure(figsize=(15, 6), facecolor='white')
    vistas = [(base, 'Base (vista inclinada)', 42, -62),
              (base, 'Base (vista de cima)', 90, -90),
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
                ax.text(x + w / 2, y + d / 2, PISO + INT_Z + 5, nome, ha='center', va='center', zorder=100)
    fig.tight_layout()
    fig.savefig(os.path.join(SAIDA, 'previa.png'), dpi=110)


if __name__ == '__main__':
    base, tampa, gab = faz_base(), faz_tampa(), faz_gabarito()

    # as placas (so o circuito impresso) nao podem bater no plastico
    for nome, (x, y, (w, d), alt) in PLACAS.items():
        placa = caixa(x, y, PISO + alt + 0.01, w, d, PCB)
        bate = (placa ^ base).volume()
        print(f'{nome:10s} interferencia: {bate:.2f} mm3')
        assert bate < 0.01, nome
    nomes = list(PLACAS)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            ax, ay, (aw, ad), _ = PLACAS[a]
            bx, by, (bw, bd), _ = PLACAS[b]
            assert ax + aw <= bx or bx + bw <= ax or ay + ad <= by or by + bd <= ay, (a, b)

    # tampa no lugar (virada) nao pode bater na base
    fechada = tampa.rotate((180, 0, 0)).translate((0, INT_Y, PISO + INT_Z + 2.4))
    print(f'tampa x base: {(fechada ^ base).volume():.2f} mm3')

    for s, nome in ((base, 'base.stl'), (tampa, 'tampa.stl'), (gab, 'gabarito.stl')):
        bb = s.bounding_box()
        tam = [bb[i + 3] - bb[i] for i in range(3)]
        print(nome, 'tamanho', [round(t, 1) for t in tam], 'pecas:', len(s.decompose()), s.status(),
              'volume cm3:', round(s.volume() / 1000, 1))
        assert max(tam) <= 256, 'nao cabe na A1'
        salva_stl(s, nome)
    previa(base, tampa)
