# gera ../mini_baja_v0/app.h com os icones (vista de cima do baja), o manifesto e as fontes
# precisa do numpy
import os, zlib, struct, numpy as np
AQUI=os.path.dirname(os.path.abspath(__file__))
RAIZ=os.path.join(os.path.dirname(AQUI),'mini_baja_v0')
FUNDO=(27,29,32); RODA=(122,129,140); LARANJA=(242,107,29)

def icone(n, ss=4):
    N=n*ss; img=np.zeros((N,N,3),float); img[:]=FUNDO
    y,x=np.mgrid[0:N,0:N]+0.5
    # desenho em coordenadas 0..100, dentro da area segura dos icones recortaveis
    x=x*100/N; y=y*100/N
    def ret(x0,y0,x1,y1,r,cor):
        dx=np.maximum(np.maximum(x0+r-x, x-(x1-r)),0); dy=np.maximum(np.maximum(y0+r-y, y-(y1-r)),0)
        img[(x>=x0)&(x<=x1)&(y>=y0)&(y<=y1)&(dx*dx+dy*dy<=r*r)]=cor
    def poli(p,cor):
        dentro=np.zeros_like(x,bool)
        for (ax,ay),(bx,by) in zip(p,p[1:]+p[:1]):
            if ay==by: continue
            cruza=((ay>y)!=(by>y)) & (x<(bx-ax)*(y-ay)/(by-ay)+ax)
            dentro^=cruza
        img[dentro]=cor
    def linha(a,b,e,cor):
        ax,ay=a; bx,by=b; vx,vy=bx-ax,by-ay
        t=np.clip(((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy),0,1)
        img[np.hypot(x-ax-t*vx,y-ay-t*vy)<=e/2]=cor
    ret(24,23,37,43,3.5,RODA); ret(63,23,76,43,3.5,RODA)
    ret(21,56,37,80,4,RODA);   ret(63,56,79,80,4,RODA)
    ret(35,31,65,35,1,LARANJA); ret(35,65,65,70,1,LARANJA)
    poli([(44,22),(56,22),(63,48),(63,78),(37,78),(37,48)],LARANJA)
    c=[(41.5,48),(58.5,48),(60,69),(40,69)]
    for a,b in zip(c,c[1:]+c[:1]): linha(a,b,2.6,FUNDO)
    linha(c[0],c[2],2.6,FUNDO); linha(c[1],c[3],2.6,FUNDO)
    return np.round(img.reshape(n,ss,n,ss,3).mean((1,3))).astype(np.uint8)

def png(a):
    n=a.shape[0]
    cru=b''.join(b'\x00'+a[i].tobytes() for i in range(n))
    def bloco(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+bloco(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+bloco(b'IDAT',zlib.compress(cru,9))+bloco(b'IEND',b'')

saida=['#pragma once','#include <Arduino.h>','',
'// gerado por gerador_da_tela/gera_app.py. Icones, manifesto e fontes para colocar o controle na tela inicial do celular','',
'''const char MANIFESTO[] PROGMEM = R"JSON({
  "name": "Mini Baja",
  "short_name": "Mini Baja",
  "lang": "pt-BR",
  "id": "/",
  "start_url": "/",
  "display": "fullscreen",
  "orientation": "landscape",
  "background_color": "#1b1d20",
  "theme_color": "#1b1d20",
  "icons": [
    {"src": "/icone-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
    {"src": "/icone-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
  ]
})JSON";''']
for n in (180,192,512):
    d=png(icone(n))
    open(os.path.join(AQUI,f'icone-{n}.png'),'wb').write(d)
    linhas=[','.join(f'0x{b:02x}' for b in d[i:i+16])+',' for i in range(0,len(d),16)]
    saida+=['',f'const uint8_t ICONE_{n}[] PROGMEM = {{',*linhas,'};']
    print(n,len(d),'bytes')
# Barlow Semi Condensed, de Jeremy Tribby, licenca SIL Open Font License 1.1
saida+=['','// fonte Barlow Semi Condensed (SIL Open Font License 1.1)']
for peso in (600,700):
    d=open(os.path.join(AQUI,f'barlow-{peso}.woff2'),'rb').read()
    linhas=[','.join(f'0x{b:02x}' for b in d[i:i+16])+',' for i in range(0,len(d),16)]
    saida+=[f'const uint8_t FONTE_{peso}[] PROGMEM = {{',*linhas,'};']
    print('fonte',peso,len(d),'bytes')
open(os.path.join(RAIZ,'app.h'),'w').write('\n'.join(saida)+'\n')
