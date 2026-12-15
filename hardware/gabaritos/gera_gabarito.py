# Gabarito 1:1 da T7 V1.3 (cabe em Carta e A4). Imprimir em "tamanho real, 100%".
import pymupdf
MM = 72/25.4
doc = pymupdf.open(); pg = doc.new_page(width=215.9*MM, height=279.4*MM)
def P(x, y): return pymupdf.Point(x*MM, y*MM)
def txt(x, y, s, size=8, rot=0, color=(0,0,0)):
    pg.insert_text(P(x, y), s, fontsize=size, rotate=rot, color=color, fontname="helv")

cx, cy = 108, 95            # centro do gabarito
D = 22.86                    # distancia entre as fileiras internas (a conferir)
pitch = 2.54
cols = [-D/2-pitch, -D/2, D/2, D/2+pitch]
nomes = [
 ["GND","NC","VN","35","33","34","TMS 14","NC","SD2","CMD"],
 ["RST","VP","26","18","19","23","5","3V3","TCK 13","SD3"],
 ["TXD","RXD","22","21","17","16","GND","5V","TDO 15","SD0"],
 ["GND","27","25","32","TDI 12","4","0","2","SD1","CLK"],
]
# contorno 40,5 x 31 (so referencia; o que vale sao as distancias entre furos)
pg.draw_rect(pymupdf.Rect((cx-15.5)*MM,(cy-20.25)*MM,(cx+15.5)*MM,(cy+20.25)*MM), color=(0.6,0.6,0.6), dashes="[3 3] 0", width=0.6)
for c,x in enumerate(cols):
    for r in range(10):
        y = cy + (r-4.5)*pitch
        pg.draw_circle(P(cx+x, y), 0.5*MM, color=(0,0,0), fill=(0,0,0))      # furo de 1 mm
        pg.draw_circle(P(cx+x, y), 0.9*MM, color=(0,0,0), width=0.4)          # ilhós de 1,8 mm
    # rotulos
    for r in range(10):
        y = cy + (r-4.5)*pitch
        if c in (0,1):
            txt(cx+x-1.6- len(nomes[c][r])*1.55, y+1.0, nomes[c][r], 6) if c==0 else None
        if c==3: txt(cx+x+1.8, y+1.0, nomes[c][r], 6)
    # fileiras internas: rotulo dentro
for r in range(10):
    y = cy + (r-4.5)*pitch
    txt(cx-D/2+1.4, y+0.9, nomes[1][r], 5.5)
    txt(cx+D/2-1.4-len(nomes[2][r])*1.5, y+0.9, nomes[2][r], 5.5)
# cotas
yy = cy + 4.5*pitch + 6
pg.draw_line(P(cx-D/2,yy),P(cx+D/2,yy),width=0.6,color=(0.8,0,0))
for x in (cx-D/2,cx+D/2): pg.draw_line(P(x,yy-2),P(x,yy+2),width=0.6,color=(0.8,0,0))
txt(cx-24, yy+7, "Distancia entre as fileiras internas: 22,86 mm (a conferir)", 8, color=(0.8,0,0))
txt(cx-24, yy+12, "Passo entre furos da mesma fileira: 2,54 mm. Furo: 1 mm.", 8)
txt(cx-24, yy+17, "Contorno tracejado: 31 x 40,5 mm (so referencia).", 8)
txt(cx-24, 22, "Gabarito da T7 V1.3, tamanho real (imprimir a 100%)", 11)
txt(cx-24, 29, "Encoste a T7 por cima: os pinos devem entrar nos furos pretos.", 8)
txt(cx-24, 34, "Se nao entrarem, anote quanto falta e me diga.", 8)
# regua de 100 mm para conferir a escala
pg.draw_line(P(58,235),P(158,235),width=0.8)
for i in range(0,101,10):
    pg.draw_line(P(58+i,235),P(58+i,238 if i%50 else 240),width=0.6)
    txt(58+i-2, 245, str(i), 7)
txt(58, 228, "Regua: tem que medir 100 mm. Se nao medir, a escala saiu errada.", 7)
doc.save("gabarito_T7_1a1.pdf")
pg.get_pixmap(dpi=110).save("gabarito_T7_preview.png")
